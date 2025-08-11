from flask import Flask, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///management_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
from database import db, login_manager
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login'

# Enable CORS for React frontend
CORS(app, origins=['http://localhost:5173'], supports_credentials=True)

# Import routes
from routes.auth import auth_bp
from routes.employee import employee_bp
from routes.admin import admin_bp
from routes.leave import leave_bp
from routes.invoice import invoice_bp
from routes.quotation import quotation_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(employee_bp, url_prefix='/api/employee')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(leave_bp, url_prefix='/api/leave')
app.register_blueprint(invoice_bp, url_prefix='/api/invoice')
app.register_blueprint(quotation_bp, url_prefix='/api/quotation')

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

@app.route('/api/health')
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Management System API is running'})

# Create database tables
with app.app_context():
    # Import models here to avoid circular imports
    from models import User, EmployeeProfile, LeaveRequest, Invoice, InvoiceItem, Quotation, QuotationItem, CompanySettings

    db.create_all()

    # Create default admin user if doesn't exist
    admin_user = User.query.filter_by(email='admin@company.com').first()
    if not admin_user:
        hashed_password = generate_password_hash('admin123', method='pbkdf2:sha256')
        admin_user = User(
            email='admin@company.com',
            password_hash=hashed_password,
            role='admin',
            is_active=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print('Default admin user created: admin@company.com / admin123')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
