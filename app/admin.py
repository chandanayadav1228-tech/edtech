"""
Admin Module
Handles user management, platform monitoring, and system administration
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.models import User, Task, Submission
from app.utils import log_activity
import mysql.connector

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    """Decorator to check admin role"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        claims = get_jwt()
        if claims['role'] != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    """Get all users in the system"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT id, name, email, role, is_verified, created_at FROM users ORDER BY created_at DESC"
        cursor.execute(query)
        users = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({'users': users}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_user(user_id):
    """Delete a user account"""
    try:
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "DELETE FROM users WHERE id = %s"
        cursor.execute(query, (user_id,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        current_user_id = get_jwt_identity()
        log_activity(int(current_user_id), f'deleted_user_{user_id}', request.remote_addr)
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/role', methods=['PUT'])
@jwt_required()
@admin_required
def update_user_role(user_id):
    """Update user role"""
    try:
        data = request.get_json()
        new_role = data.get('role')
        
        if new_role not in ['student', 'company', 'admin']:
            return jsonify({'error': 'Invalid role'}), 400
        
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "UPDATE users SET role = %s WHERE id = %s"
        cursor.execute(query, (new_role, user_id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        current_user_id = get_jwt_identity()
        log_activity(int(current_user_id), f'updated_user_role_{user_id}_to_{new_role}', request.remote_addr)
        
        return jsonify({'message': 'User role updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/system/stats', methods=['GET'])
@jwt_required()
@admin_required
def get_system_stats():
    """Get system-wide statistics"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        # Get various counts
        cursor.execute("SELECT COUNT(*) as total FROM users")
        total_users = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'student'")
        total_students = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'company'")
        total_companies = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM tasks")
        total_tasks = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM submissions")
        total_submissions = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM ratings")
        total_ratings = cursor.fetchone()['total']
        
        cursor.execute("SELECT AVG(rating) as avg_rating FROM ratings")
        avg_rating_data = cursor.fetchone()
        avg_rating = avg_rating_data['avg_rating'] if avg_rating_data['avg_rating'] else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'stats': {
                'total_users': total_users,
                'total_students': total_students,
                'total_companies': total_companies,
                'total_tasks': total_tasks,
                'total_submissions': total_submissions,
                'total_evaluations': total_ratings,
                'average_rating': float(avg_rating) if avg_rating else 0
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/audit-log', methods=['GET'])
@jwt_required()
@admin_required
def get_audit_log():
    """Get system audit log"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT al.*, u.name as user_name, u.email as user_email 
                  FROM audit_log al 
                  LEFT JOIN users u ON al.user_id = u.id 
                  ORDER BY al.timestamp DESC 
                  LIMIT 100"""
        cursor.execute(query)
        logs = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({'audit_log': logs}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required
def get_admin_stats():
    """Get admin dashboard statistics"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        # Get user counts
        cursor.execute("SELECT COUNT(*) as total FROM users")
        total_users = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'student'")
        students = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'company'")
        companies = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'admin'")
        admin_users = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE is_verified = 1")
        verified_users = cursor.fetchone()['total']
        
        # Get task counts
        cursor.execute("SELECT COUNT(*) as total FROM tasks")
        total_tasks = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM tasks WHERE is_active = 1")
        active_tasks = cursor.fetchone()['total']
        
        # Get submission counts
        cursor.execute("SELECT COUNT(*) as total FROM submissions")
        total_submissions = cursor.fetchone()['total']
        
        # Get active users (rough estimate - users who have logged in recently)
        # For now, just return total users as active
        active_users_30d = total_users
        
        # Calculate completion rate (submissions / tasks ratio)
        completion_rate = (total_submissions / total_tasks * 100) if total_tasks > 0 else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_users': total_users,
            'students': students,
            'companies': companies,
            'admin_users': admin_users,
            'verified_users': verified_users,
            'total_tasks': total_tasks,
            'active_tasks': active_tasks,
            'total_submissions': total_submissions,
            'active_users_30d': active_users_30d,
            'completion_rate': round(completion_rate, 1)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
@admin_required
def get_user_details(user_id):
    """Get detailed user information"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        # Get user info
        cursor.execute("SELECT id, name, email, role, is_verified, created_at FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get profile info based on role
        profile = None
        if user['role'] == 'student':
            cursor.execute("SELECT * FROM student_profiles WHERE user_id = %s", (user_id,))
            profile = cursor.fetchone()
        elif user['role'] == 'company':
            cursor.execute("SELECT * FROM company_profiles WHERE user_id = %s", (user_id,))
            profile = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        user['profile'] = profile
        return jsonify({'user': user}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@jwt_required()
@admin_required
def update_user_status(user_id):
    """Update user verification status"""
    try:
        data = request.get_json()
        is_verified = data.get('is_verified', False)
        
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "UPDATE users SET is_verified = %s WHERE id = %s"
        cursor.execute(query, (is_verified, user_id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        current_user_id = get_jwt_identity()
        log_activity(int(current_user_id), f'updated_user_status_{user_id}_to_{is_verified}', request.remote_addr)
        
        return jsonify({'message': 'User status updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/tasks', methods=['GET'])
@jwt_required()
@admin_required
def get_all_tasks():
    """Get all tasks with company information"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """
        SELECT t.*, u.name as company_name, 
               COUNT(s.id) as submission_count
        FROM tasks t
        LEFT JOIN users u ON t.company_id = u.id
        LEFT JOIN submissions s ON t.id = s.task_id
        GROUP BY t.id, u.name
        ORDER BY t.created_at DESC
        """
        cursor.execute(query)
        tasks = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({'tasks': tasks}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
@admin_required
def get_task_details(task_id):
    """Get detailed task information"""
    try:
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """
        SELECT t.*, u.name as company_name, 
               COUNT(s.id) as submission_count
        FROM tasks t
        LEFT JOIN users u ON t.company_id = u.id
        LEFT JOIN submissions s ON t.id = s.task_id
        WHERE t.id = %s
        GROUP BY t.id, u.name
        """
        cursor.execute(query, (task_id,))
        task = cursor.fetchone()
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        cursor.close()
        conn.close()
        
        return jsonify({'task': task}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/tasks/<int:task_id>/status', methods=['PUT'])
@jwt_required()
@admin_required
def update_task_status(task_id):
    """Update task active status"""
    try:
        data = request.get_json()
        is_active = data.get('is_active', False)
        
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "UPDATE tasks SET is_active = %s WHERE id = %s"
        cursor.execute(query, (is_active, task_id))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        current_user_id = get_jwt_identity()
        log_activity(int(current_user_id), f'updated_task_status_{task_id}_to_{is_active}', request.remote_addr)
        
        return jsonify({'message': 'Task status updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500