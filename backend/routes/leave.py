from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database import db
from models import LeaveRequest, User
from datetime import datetime

leave_bp = Blueprint('leave', __name__)

@leave_bp.route('/request', methods=['POST'])
@login_required
def create_leave_request():
    try:
        data = request.get_json()

        # Validation
        required_fields = ['start_date', 'end_date', 'reason']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()

        if start_date > end_date:
            return jsonify({'error': 'Start date cannot be after end date'}), 400

        if start_date < datetime.now().date():
            return jsonify({'error': 'Cannot request leave for past dates'}), 400

        # Check for overlapping leave requests
        existing_leave = LeaveRequest.query.filter(
            LeaveRequest.employee_id == current_user.id,
            LeaveRequest.status.in_(['pending', 'approved']),
            LeaveRequest.start_date <= end_date,
            LeaveRequest.end_date >= start_date
        ).first()

        if existing_leave:
            return jsonify({'error': 'You already have a leave request for overlapping dates'}), 400

        # Create leave request
        leave_request = LeaveRequest(
            employee_id=current_user.id,
            start_date=start_date,
            end_date=end_date,
            reason=data['reason'].strip(),
            status='pending'
        )

        db.session.add(leave_request)
        db.session.commit()

        return jsonify({
            'message': 'Leave request submitted successfully',
            'leave_request': {
                'id': leave_request.id,
                'start_date': leave_request.start_date.isoformat(),
                'end_date': leave_request.end_date.isoformat(),
                'reason': leave_request.reason,
                'status': leave_request.status,
                'created_at': leave_request.created_at.isoformat()
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@leave_bp.route('/my-requests', methods=['GET'])
@login_required
def get_my_leave_requests():
    try:
        leave_requests = LeaveRequest.query.filter_by(employee_id=current_user.id)\
            .order_by(LeaveRequest.created_at.desc()).all()

        requests_data = []
        for leave in leave_requests:
            approver_name = None
            if leave.approver and leave.approver.profile:
                approver_name = leave.approver.profile.full_name
            elif leave.approver:
                approver_name = leave.approver.email

            requests_data.append({
                'id': leave.id,
                'start_date': leave.start_date.isoformat(),
                'end_date': leave.end_date.isoformat(),
                'reason': leave.reason,
                'status': leave.status,
                'admin_notes': leave.admin_notes,
                'approver_name': approver_name,
                'created_at': leave.created_at.isoformat(),
                'updated_at': leave.updated_at.isoformat()
            })

        return jsonify({'leave_requests': requests_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@leave_bp.route('/all', methods=['GET'])
@login_required
def get_all_leave_requests():
    # Only admin can view all leave requests
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    try:
        status_filter = request.args.get('status')

        query = LeaveRequest.query
        if status_filter:
            query = query.filter_by(status=status_filter)

        leave_requests = query.order_by(LeaveRequest.created_at.desc()).all()

        requests_data = []
        for leave in leave_requests:
            employee_name = leave.employee.profile.full_name if leave.employee.profile else leave.employee.email
            approver_name = None
            if leave.approver and leave.approver.profile:
                approver_name = leave.approver.profile.full_name
            elif leave.approver:
                approver_name = leave.approver.email

            requests_data.append({
                'id': leave.id,
                'employee_id': leave.employee_id,
                'employee_name': employee_name,
                'employee_email': leave.employee.email,
                'start_date': leave.start_date.isoformat(),
                'end_date': leave.end_date.isoformat(),
                'reason': leave.reason,
                'status': leave.status,
                'admin_notes': leave.admin_notes,
                'approver_name': approver_name,
                'created_at': leave.created_at.isoformat(),
                'updated_at': leave.updated_at.isoformat()
            })

        return jsonify({'leave_requests': requests_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@leave_bp.route('/<int:leave_id>/approve', methods=['PUT'])
@login_required
def approve_leave_request(leave_id):
    # Only admin can approve leave requests
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    try:
        data = request.get_json()
        leave_request = LeaveRequest.query.get(leave_id)

        if not leave_request:
            return jsonify({'error': 'Leave request not found'}), 404

        if leave_request.status != 'pending':
            return jsonify({'error': 'Can only approve pending leave requests'}), 400

        action = data.get('action')  # 'approve' or 'reject'
        admin_notes = data.get('admin_notes', '').strip()

        if action not in ['approve', 'reject']:
            return jsonify({'error': 'Action must be either "approve" or "reject"'}), 400

        leave_request.status = 'approved' if action == 'approve' else 'rejected'
        leave_request.admin_notes = admin_notes
        leave_request.approved_by = current_user.id
        leave_request.updated_at = datetime.utcnow()

        db.session.commit()

        return jsonify({
            'message': f'Leave request {action}d successfully',
            'leave_request': {
                'id': leave_request.id,
                'status': leave_request.status,
                'admin_notes': leave_request.admin_notes,
                'updated_at': leave_request.updated_at.isoformat()
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@leave_bp.route('/<int:leave_id>', methods=['DELETE'])
@login_required
def delete_leave_request(leave_id):
    try:
        leave_request = LeaveRequest.query.get(leave_id)

        if not leave_request:
            return jsonify({'error': 'Leave request not found'}), 404

        # Employees can only delete their own pending requests
        if current_user.role == 'employee':
            if leave_request.employee_id != current_user.id:
                return jsonify({'error': 'You can only delete your own leave requests'}), 403
            if leave_request.status != 'pending':
                return jsonify({'error': 'Can only delete pending leave requests'}), 400

        # Admin can delete any leave request
        db.session.delete(leave_request)
        db.session.commit()

        return jsonify({'message': 'Leave request deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
