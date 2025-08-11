from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database import db
from models import User, EmployeeProfile, LeaveRequest
from datetime import datetime

employee_bp = Blueprint('employee', __name__)

def require_employee():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    if current_user.role not in ['employee', 'admin']:
        return jsonify({'error': 'Employee access required'}), 403
    return None

@employee_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    error = require_employee()
    if error:
        return error

    try:
        profile = current_user.profile
        if not profile:
            return jsonify({'error': 'Profile not found'}), 404

        return jsonify({
            'profile': {
                'id': profile.id,
                'full_name': profile.full_name,
                'phone': profile.phone,
                'address': profile.address,
                'bank_account_number': profile.bank_account_number,
                'bank_name': profile.bank_name,
                'bank_branch': profile.bank_branch,
                'employee_id': profile.employee_id,
                'department': profile.department,
                'position': profile.position,
                'hire_date': profile.hire_date.isoformat() if profile.hire_date else None,
                'salary': profile.salary,
                'updated_at': profile.updated_at.isoformat()
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    error = require_employee()
    if error:
        return error

    try:
        data = request.get_json()
        profile = current_user.profile

        if not profile:
            return jsonify({'error': 'Profile not found'}), 404

        # Update allowed fields for employees
        allowed_fields = ['full_name', 'phone', 'address', 'bank_account_number', 'bank_name', 'bank_branch']

        for field in allowed_fields:
            if field in data:
                setattr(profile, field, data[field])

        profile.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({
            'message': 'Profile updated successfully',
            'profile': {
                'id': profile.id,
                'full_name': profile.full_name,
                'phone': profile.phone,
                'address': profile.address,
                'bank_account_number': profile.bank_account_number,
                'bank_name': profile.bank_name,
                'bank_branch': profile.bank_branch,
                'employee_id': profile.employee_id,
                'department': profile.department,
                'position': profile.position,
                'hire_date': profile.hire_date.isoformat() if profile.hire_date else None,
                'salary': profile.salary,
                'updated_at': profile.updated_at.isoformat()
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard():
    error = require_employee()
    if error:
        return error

    try:
        # Get employee's leave requests summary
        total_leaves = LeaveRequest.query.filter_by(employee_id=current_user.id).count()
        pending_leaves = LeaveRequest.query.filter_by(employee_id=current_user.id, status='pending').count()
        approved_leaves = LeaveRequest.query.filter_by(employee_id=current_user.id, status='approved').count()

        # Get recent leave requests
        recent_leaves = LeaveRequest.query.filter_by(employee_id=current_user.id)\
            .order_by(LeaveRequest.created_at.desc()).limit(5).all()

        leaves_data = []
        for leave in recent_leaves:
            leaves_data.append({
                'id': leave.id,
                'start_date': leave.start_date.isoformat(),
                'end_date': leave.end_date.isoformat(),
                'reason': leave.reason,
                'status': leave.status,
                'created_at': leave.created_at.isoformat()
            })

        return jsonify({
            'dashboard': {
                'leave_summary': {
                    'total': total_leaves,
                    'pending': pending_leaves,
                    'approved': approved_leaves
                },
                'recent_leaves': leaves_data,
                'profile_complete': bool(current_user.profile and
                                       current_user.profile.full_name and
                                       current_user.profile.phone)
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
