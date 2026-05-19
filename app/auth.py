"""
Authentication module with JWT and role-based access control
Handles user registration, login, and verification
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from app.models import User
from app.utils import encrypt_data, decrypt_data, log_activity
import re

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    return True, "Valid"

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    User registration endpoint
    Expected JSON: {name, email, password, role, company_details/student_details}
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'password']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate email
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password
        is_valid, message = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Check if user already exists
        existing_user = User.find_by_email(data['email'])
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409
        
        # Set role (default to student)
        role = data.get('role', 'student')
        if role not in ['student', 'company']:
            return jsonify({'error': 'Invalid role'}), 400
        
        # Create user
        user_id = User.create(data['name'], data['email'], data['password'], role)
        
        # Encrypt sensitive data if provided
        sensitive_data = {}
        if role == 'company' and 'company_details' in data:
            sensitive_data = data['company_details']
        elif role == 'student' and 'student_details' in data:
            sensitive_data = data['student_details']
        
        if sensitive_data:
            encrypted = encrypt_data(str(sensitive_data), current_app.config['AES_ENCRYPTION_KEY'])
            conn = current_app.db()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET encrypted_data = %s WHERE id = %s", (encrypted, user_id))
            conn.commit()
            cursor.close()
            conn.close()
        
        # Log registration
        log_activity(user_id, 'user_registered', request.remote_addr)
        
        # Create access token
        access_token = create_access_token(identity=str(user_id), additional_claims={
            'email': data['email'],
            'role': role
        })
        
        return jsonify({
            'message': 'Registration successful',
            'access_token': access_token,
            'user': {
                'id': user_id,
                'name': data['name'],
                'email': data['email'],
                'role': role
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    User login endpoint
    Expected JSON: {email, password}
    """
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        # Find user by email
        user = User.find_by_email(data['email'])
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Verify password
        if not User.verify_password(user['password'], data['password']):
            log_activity(user['id'], 'failed_login_attempt', request.remote_addr)
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Check if user is verified (skip for admin)
        if not user['is_verified'] and user['role'] != 'admin':
            return jsonify({'error': 'Account not verified. Please contact admin.'}), 403
        
        # Create access token with user identity
        access_token = create_access_token(identity=str(user['id']), additional_claims={
            'email': user['email'],
            'role': user['role']
        })
        
        # Log successful login
        log_activity(user['id'], 'user_logged_in', request.remote_addr)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'role': user['role'],
                'is_verified': user['is_verified']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        user = User.find_by_id(int(current_user_id))
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Remove sensitive data
        user.pop('password', None)
        
        # Decrypt additional data if exists
        if user.get('encrypted_data'):
            try:
                decrypted = decrypt_data(user['encrypted_data'], 
                                        current_app.config['AES_ENCRYPTION_KEY'])
                user['additional_data'] = eval(decrypted)  # Use with caution in production
            except:
                user['additional_data'] = {}
        
        return jsonify({'user': user}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/verify/<int:user_id>', methods=['PUT'])
@jwt_required()
def verify_user(user_id):
    """Admin endpoint to verify user accounts"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Only admin can verify users
        if claims['role'] != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        User.update_verification(user_id)
        log_activity(int(current_user_id), f'verified_user_{user_id}', request.remote_addr)
        
        return jsonify({'message': 'User verified successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout (client-side token discard)"""
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    log_activity(int(current_user_id), 'user_logged_out', request.remote_addr)
    return jsonify({'message': 'Logout successful'}), 200