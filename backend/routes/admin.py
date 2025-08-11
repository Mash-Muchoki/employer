from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database import db
from models import User, EmployeeProfile, LeaveRequest, Invoice, Quotation
from datetime import datetime, timedelta
from sqlalchemy import func, extract

admin_bp = Blueprint('admin', __name__)

def require_admin():
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    return None

@admin_bp.route('/dashboard', methods=['GET'])
@login_required
def get_admin_dashboard():
    error = require_admin()
    if error:
        return error

    try:
        # Employee statistics
        total_employees = User.query.filter_by(role='employee').count()
        active_employees = User.query.filter_by(role='employee', is_active=True).count()

        # Leave statistics
        pending_leaves = LeaveRequest.query.filter_by(status='pending').count()
        total_leaves_this_month = LeaveRequest.query.filter(
            extract('month', LeaveRequest.created_at) == datetime.now().month,
            extract('year', LeaveRequest.created_at) == datetime.now().year
        ).count()

        # Invoice and quotation statistics
        total_invoices = Invoice.query.count()
        total_quotations = Quotation.query.count()

        # Recent activity
        recent_employees = User.query.filter_by(role='employee')\
            .order_by(User.created_at.desc()).limit(5).all()

        recent_leaves = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).limit(5).all()

        employees_data = []
        for emp in recent_employees:
            profile_data = {}
            if emp.profile:
                profile_data = {
                    'full_name': emp.profile.full_name,
                    'department': emp.profile.department,
                    'position': emp.profile.position
                }
            employees_data.append({
                'id': emp.id,
                'email': emp.email,
                'created_at': emp.created_at.isoformat(),
                'is_active': emp.is_active,
                'profile': profile_data
            })

        leaves_data = []
        for leave in recent_leaves:
            employee_name = leave.employee.profile.full_name if leave.employee.profile else leave.employee.email
            leaves_data.append({
                'id': leave.id,
                'employee_name': employee_name,
                'start_date': leave.start_date.isoformat(),
                'end_date': leave.end_date.isoformat(),
                'status': leave.status,
                'created_at': leave.created_at.isoformat()
            })

        return jsonify({
            'dashboard': {
                'stats': {
                    'total_employees': total_employees,
                    'active_employees': active_employees,
                    'pending_leaves': pending_leaves,
                    'leaves_this_month': total_leaves_this_month,
                    'total_invoices': total_invoices,
                    'total_quotations': total_quotations
                },
                'recent_employees': employees_data,
                'recent_leaves': leaves_data
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/employees', methods=['GET'])
@login_required
def get_all_employees():
    error = require_admin()
    if error:
        return error

    try:
        employees = User.query.filter_by(role='employee').all()
        employees_data = []

        for emp in employees:
            profile_data = {}
            if emp.profile:
                profile_data = {
                    'full_name': emp.profile.full_name,
                    'phone': emp.profile.phone,
                    'address': emp.profile.address,
                    'bank_account_number': emp.profile.bank_account_number,
                    'bank_name': emp.profile.bank_name,
                    'bank_branch': emp.profile.bank_branch,
                    'employee_id': emp.profile.employee_id,
                    'department': emp.profile.department,
                    'position': emp.profile.position,
                    'hire_date': emp.profile.hire_date.isoformat() if emp.profile.hire_date else None,
                    'salary': emp.profile.salary
                }

            employees_data.append({
                'id': emp.id,
                'email': emp.email,
                'is_active': emp.is_active,
                'created_at': emp.created_at.isoformat(),
                'profile': profile_data
            })

        return jsonify({'employees': employees_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/employees/<int:employee_id>', methods=['PUT'])
@login_required
def update_employee(employee_id):
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()
        employee = User.query.get(employee_id)

        if not employee or employee.role != 'employee':
            return jsonify({'error': 'Employee not found'}), 404

        # Update user status
        if 'is_active' in data:
            employee.is_active = data['is_active']

        # Update profile if exists
        if employee.profile and 'profile' in data:
            profile_data = data['profile']
            allowed_fields = ['full_name', 'phone', 'address', 'bank_account_number',
                            'bank_name', 'bank_branch', 'employee_id', 'department',
                            'position', 'salary']

            for field in allowed_fields:
                if field in profile_data:
                    setattr(employee.profile, field, profile_data[field])

            if 'hire_date' in profile_data and profile_data['hire_date']:
                employee.profile.hire_date = datetime.strptime(profile_data['hire_date'], '%Y-%m-%d').date()

            employee.profile.updated_at = datetime.utcnow()

        db.session.commit()

        return jsonify({'message': 'Employee updated successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/employees/<int:employee_id>', methods=['DELETE'])
@login_required
def delete_employee(employee_id):
    error = require_admin()
    if error:
        return error

    try:
        employee = User.query.get(employee_id)

        if not employee or employee.role != 'employee':
            return jsonify({'error': 'Employee not found'}), 404

        # Soft delete - just deactivate
        employee.is_active = False
        db.session.commit()

        return jsonify({'message': 'Employee deactivated successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/payroll', methods=['GET'])
@login_required
def get_payroll_data():
    error = require_admin()
    if error:
        return error

    try:
        employees = User.query.filter_by(role='employee', is_active=True).all()
        payroll_data = []

        for emp in employees:
            if emp.profile:
                payroll_data.append({
                    'id': emp.id,
                    'employee_id': emp.profile.employee_id,
                    'full_name': emp.profile.full_name,
                    'department': emp.profile.department,
                    'position': emp.profile.position,
                    'bank_name': emp.profile.bank_name,
                    'bank_account_number': emp.profile.bank_account_number,
                    'bank_branch': emp.profile.bank_branch,
                    'salary': emp.profile.salary,
                    'hire_date': emp.profile.hire_date.isoformat() if emp.profile.hire_date else None
                })

        return jsonify({'payroll': payroll_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
