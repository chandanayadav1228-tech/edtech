"""
Task Management Module
Handles CRUD operations for internship tasks
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.models import Task
from app.utils import log_activity
from datetime import datetime

tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/', methods=['POST'])
@jwt_required()
def create_task():
    """Company creates a new task"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Only companies can post tasks
        if claims['role'] != 'company':
            return jsonify({'error': 'Only companies can post tasks'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'description', 'category', 'difficulty', 'duration_days', 'points']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Parse deadline if provided
        deadline = None
        if data.get('deadline'):
            try:
                deadline = datetime.strptime(data['deadline'], '%Y-%m-%d')
            except:
                return jsonify({'error': 'Invalid deadline format. Use YYYY-MM-DD'}), 400
        
        # Create task
        task_id = Task.create(
            title=data['title'],
            description=data['description'],
            company_id=int(current_user_id),
            category=data['category'],
            difficulty=data['difficulty'],
            duration_days=int(data['duration_days']),
            points=int(data['points']),
            deadline=deadline
        )
        
        # Log activity
        log_activity(int(current_user_id), f'created_task_{task_id}', request.remote_addr)
        
        return jsonify({
            'message': 'Task created successfully',
            'task_id': task_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/', methods=['GET'])
def get_all_tasks():
    """Get all active tasks (public access)"""
    try:
        tasks = Task.get_all_active()
        return jsonify({'tasks': tasks}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/company', methods=['GET'])
@jwt_required()
def get_company_tasks():
    """Get tasks for the logged-in company"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims['role'] != 'company':
            return jsonify({'error': 'Company access required'}), 403
        
        tasks = Task.get_by_company(int(current_user_id))
        return jsonify({'tasks': tasks}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task by ID"""
    try:
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        return jsonify({'task': task}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Update a task (company only)"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Verify ownership
        task = Task.get_by_id(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        if task['company_id'] != int(current_user_id):
            return jsonify({'error': 'You can only update your own tasks'}), 403
        
        data = request.get_json()
        
        # Update allowed fields
        allowed_fields = ['title', 'description', 'category', 'difficulty', 
                         'duration_days', 'points', 'is_active', 'deadline']
        update_data = {}
        
        for field in allowed_fields:
            if field in data:
                if field == 'deadline' and data[field]:
                    try:
                        update_data[field] = datetime.strptime(data[field], '%Y-%m-%d')
                    except:
                        return jsonify({'error': 'Invalid deadline format'}), 400
                else:
                    update_data[field] = data[field]
        
        if update_data:
            Task.update(task_id, **update_data)
            log_activity(int(current_user_id), f'updated_task_{task_id}', request.remote_addr)
        
        return jsonify({'message': 'Task updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a task (company only)"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Verify ownership
        task = Task.get_by_id(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        if task['company_id'] != int(current_user_id) and claims['role'] != 'admin':
            return jsonify({'error': 'You can only delete your own tasks'}), 403
        
        Task.delete(task_id)
        log_activity(int(current_user_id), f'deleted_task_{task_id}', request.remote_addr)
        
        return jsonify({'message': 'Task deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500