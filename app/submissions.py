"""
Task Submission Module
Handles file uploads and submission management
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.models import Submission, Task, JobOffer
from app.utils import log_activity, allowed_file
import os
from werkzeug.utils import secure_filename

submissions_bp = Blueprint('submissions', __name__)

@submissions_bp.route('/', methods=['POST'])
@jwt_required()
def submit_task():
    """Student submits a completed task"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Only students can submit tasks
        if claims['role'] != 'student':
            return jsonify({'error': 'Only students can submit tasks'}), 403
        
        # Check if submission is via form data or JSON
        if request.files:
            # File upload submission
            task_id = request.form.get('task_id')
            submission_text = request.form.get('submission_text')
            file = request.files.get('file')
            
            if not task_id:
                return jsonify({'error': 'Task ID required'}), 400
            
            # Handle file upload
            file_path = None
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{int(current_user_id)}_{task_id}_{file.filename}")
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
            elif file:
                return jsonify({'error': 'File type not allowed'}), 400
            
            # Create submission
            submission_id = Submission.create(
                student_id=int(current_user_id),
                task_id=int(task_id) if task_id else None,
                file_path=file_path,
                submission_text=submission_text
            )
            
        else:
            # JSON submission
            data = request.get_json()
            task_id = data.get('task_id')
            submission_text = data.get('submission_text')
            
            if not task_id:
                return jsonify({'error': 'Task ID required'}), 400
            
            submission_id = Submission.create(
                student_id=int(current_user_id),
                task_id=int(task_id),
                submission_text=submission_text
            )
        
        # Log activity
        log_activity(int(current_user_id), f'submitted_task_{task_id}', request.remote_addr)
        
        return jsonify({
            'message': 'Task submitted successfully',
            'submission_id': submission_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@submissions_bp.route('/my-submissions', methods=['GET'])
@jwt_required()
def get_my_submissions():
    """Get submissions for the logged-in student"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims['role'] != 'student':
            return jsonify({'error': 'Student access required'}), 403
        
        submissions = Submission.get_by_student(int(current_user_id))
        return jsonify({'submissions': submissions}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@submissions_bp.route('/task/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task_submissions(task_id):
    """Get submissions for a specific task (company only)"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Verify the task belongs to the company
        task = Task.get_by_id(task_id)
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        if task['company_id'] != int(current_user_id) and claims['role'] != 'admin':
            return jsonify({'error': 'You can only view submissions for your own tasks'}), 403
        
        submissions = Submission.get_by_task(task_id)
        return jsonify({'submissions': submissions}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@submissions_bp.route('/<int:submission_id>/status', methods=['PUT'])
@jwt_required()
def update_submission_status(submission_id):
    """Update submission status (company only)"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        data = request.get_json()
        status = data.get('status')
        
        if not status or status not in ['pending', 'approved', 'rejected', 'needs_revision']:
            return jsonify({'error': 'Invalid status'}), 400
        
        Submission.update_status(submission_id, status)
        log_activity(int(current_user_id), f'updated_submission_status_{submission_id}', request.remote_addr)
        
        return jsonify({'message': 'Submission status updated successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@submissions_bp.route('/<int:submission_id>/offer', methods=['POST'])
@jwt_required()
def send_job_offer(submission_id):
    """Send a job offer to a student who submitted a task"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()

        if claims['role'] != 'company':
            return jsonify({'error': 'Company access required'}), 403

        submission = Submission.get_by_submission(submission_id)
        if not submission:
            return jsonify({'error': 'Submission not found'}), 404

        task = Task.get_by_id(submission['task_id'])
        if not task or task['company_id'] != int(current_user_id):
            return jsonify({'error': 'You can only send offers for your own task submissions'}), 403

        data = request.get_json() or {}
        message = data.get('message', '').strip()
        if not message:
            return jsonify({'error': 'Offer message required'}), 400

        JobOffer.create(
            submission_id=submission_id,
            company_id=int(current_user_id),
            student_id=submission['student_id'],
            message=message
        )

        log_activity(int(current_user_id), f'sent_job_offer_{submission_id}', request.remote_addr)
        return jsonify({'message': 'Job offer sent to student successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500