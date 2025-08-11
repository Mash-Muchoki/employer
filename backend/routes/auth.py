from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models import User, EmployeeProfile
import re

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        full_name = data.get('full_name', '').strip()

        # Validation
        if not email or not password or not full_name:
            return jsonify({'error': 'Email, password, and full name are required'}), 400

        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400

        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters long'}), 400

        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'error': 'User with this email already exists'}), 400

        # Create new user
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(
            email=email,
            password_hash=password_hash,
            role='employee'
        )

        db.session.add(new_user)
        db.session.flush()  # Get the user ID

        # Create employee profile
        profile = EmployeeProfile(
            user_id=new_user.id,
            full_name=full_name
        )

        db.session.add(profile)
        db.session.commit()

        return jsonify({
            'message': 'Registration successful',
            'user': {
                'id': new_user.id,
                'email': new_user.email,
                'role': new_user.role,
                'full_name': full_name
            }
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': 'Invalid email or password'}), 401

        if not user.is_active:
            return jsonify({'error': 'Account is deactivated'}), 401

        login_user(user, remember=True)

        # Get user profile data
        profile_data = {}
        if user.profile:
            profile_data = {
                'full_name': user.profile.full_name,
                'phone': user.profile.phone,
                'address': user.profile.address,
                'bank_account_number': user.profile.bank_account_number,
                'bank_name': user.profile.bank_name,
                'bank_branch': user.profile.bank_branch,
                'employee_id': user.profile.employee_id,
                'department': user.profile.department,
                'position': user.profile.position,
                'hire_date': user.profile.hire_date.isoformat() if user.profile.hire_date else None,
                'salary': user.profile.salary
            }

        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'email': user.email,
                'role': user.role,
                'profile': profile_data
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    try:
        profile_data = {}
        if current_user.profile:
            profile_data = {
                'full_name': current_user.profile.full_name,
                'phone': current_user.profile.phone,
                'address': current_user.profile.address,
                'bank_account_number': current_user.profile.bank_account_number,
                'bank_name': current_user.profile.bank_name,
                'bank_branch': current_user.profile.bank_branch,
                'employee_id': current_user.profile.employee_id,
                'department': current_user.profile.department,
                'position': current_user.profile.position,
                'hire_date': current_user.profile.hire_date.isoformat() if current_user.profile.hire_date else None,
                'salary': current_user.profile.salary
            }

        return jsonify({
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'role': current_user.role,
                'profile': profile_data
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'role': current_user.role
            }
        }), 200
    else:
        return jsonify({'authenticated': False}), 200
