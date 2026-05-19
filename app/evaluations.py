"""
Evaluation and Skill Profile Module
Handles ratings, feedback, and skill profile generation
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.models import Rating, Submission, Task, SkillProfile
from app.utils import log_activity

evaluations_bp = Blueprint('evaluations', __name__)

@evaluations_bp.route('/submission/<int:submission_id>', methods=['POST'])
@jwt_required()
def rate_submission(submission_id):
    """
    Company rates a student's submission
    Expected JSON: {rating: 1-5, feedback: str, skill_score: int}
    """
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Only companies can rate
        if claims['role'] != 'company':
            return jsonify({'error': 'Only companies can rate submissions'}), 403
        
        # Get submission details
        submission = Submission.get_by_submission(submission_id)
        if not submission:
            return jsonify({'error': 'Submission not found'}), 404
        
        # Verify task ownership
        task = Task.get_by_id(submission['task_id'])
        if task['company_id'] != int(current_user_id):
            return jsonify({'error': 'You can only rate submissions for your own tasks'}), 403
        
        data = request.get_json()
        
        # Validate rating
        rating_value = data.get('rating')
        if not rating_value or not (1 <= rating_value <= 5):
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        feedback = data.get('feedback', '')
        skill_score = data.get('skill_score', 0)
        
        # Create rating
        Rating.create(submission_id, int(current_user_id), rating_value, feedback, skill_score)
        
        # Update submission status to approved if rating is good
        if rating_value >= 3:
            Submission.update_status(submission_id, 'approved')
        else:
            Submission.update_status(submission_id, 'needs_revision')
        
        # Update or create student's skill profile (Aggregation Algorithm)
        skill_profile = SkillProfile.update_or_create(submission['student_id'])
        
        # Log activity
        log_activity(int(current_user_id), f'rated_submission_{submission_id}', request.remote_addr)
        
        return jsonify({
            'message': 'Rating submitted successfully',
            'skill_profile': skill_profile
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@evaluations_bp.route('/student/<int:student_id>/skill-profile', methods=['GET'])
@jwt_required()
def get_skill_profile(student_id):
    """Get verified skill profile for a student"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Students can view their own profile, companies can view any
        if claims['role'] == 'student' and int(current_user_id) != student_id:
            return jsonify({'error': 'You can only view your own profile'}), 403
        
        profile = SkillProfile.get_by_student(student_id)
        
        if not profile:
            return jsonify({'message': 'No skill profile available yet'}), 404
        
        # Get detailed ratings
        ratings = Rating.get_student_ratings(student_id)
        
        return jsonify({
            'skill_profile': profile,
            'evaluations': ratings
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@evaluations_bp.route('/dashboard/stats', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    """Get aggregated statistics for dashboard"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        stats = {}
        
        if claims['role'] == 'student':
            # Student stats
            submissions = Submission.get_by_student(int(current_user_id))
            stats['total_submissions'] = len(submissions)
            stats['approved_submissions'] = len([s for s in submissions if s['status'] == 'approved'])
            stats['pending_submissions'] = len([s for s in submissions if s['status'] == 'pending'])
            
            profile = SkillProfile.get_by_student(int(current_user_id))
            if profile:
                stats['overall_rating'] = profile['overall_rating']
                stats['verified_skills'] = len(profile.get('skills_verified', []))
                stats['total_points'] = profile['total_points']
                stats['completed_tasks'] = stats['approved_submissions']  # Add this for dashboard compatibility
            else:
                stats['overall_rating'] = 0
                stats['verified_skills'] = 0
                stats['total_points'] = 0
                stats['completed_tasks'] = 0
                
        elif claims['role'] == 'company':
            # Company stats
            tasks = Task.get_by_company(int(current_user_id))
            stats['total_tasks'] = len(tasks)
            stats['active_tasks'] = len([t for t in tasks if t['is_active']])
            
            # Get submissions for company tasks
            all_submissions = []
            for task in tasks:
                submissions = Submission.get_by_task(task['id'])
                all_submissions.extend(submissions)
            
            stats['total_submissions_received'] = len(all_submissions)
            stats['submissions_pending_review'] = len([s for s in all_submissions if s['status'] == 'pending'])
            
        return jsonify({'stats': stats}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500