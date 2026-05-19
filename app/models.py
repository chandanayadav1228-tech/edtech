"""
Database models and ORM-like operations
Handles all database interactions
"""

from flask import current_app
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

class User:
    """User model for authentication and profile management"""
    
    @staticmethod
    def create(name, email, password, role='student'):
        """Create a new user"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        try:
            hashed_password = generate_password_hash(password)
            query = """INSERT INTO users (name, email, password, role, is_verified) 
                      VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, email, hashed_password, role, True))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM users WHERE email = %s"
        cursor.execute(query, (email,))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return user
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM users WHERE id = %s"
        cursor.execute(query, (user_id,))
        user = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return user
    
    @staticmethod
    def verify_password(stored_password, provided_password):
        """Verify password hash"""
        return check_password_hash(stored_password, provided_password)
    
    @staticmethod
    def update_verification(user_id):
        """Mark user as verified"""
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "UPDATE users SET is_verified = TRUE WHERE id = %s"
        cursor.execute(query, (user_id,))
        conn.commit()
        
        cursor.close()
        conn.close()

class Task:
    """Task model for internship assignments"""
    
    @staticmethod
    def create(title, description, company_id, category, difficulty, duration_days, points, deadline=None):
        """Create a new task"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """INSERT INTO tasks (title, description, company_id, category, difficulty, 
                  duration_days, points, deadline, is_active) 
                  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        cursor.execute(query, (title, description, company_id, category, difficulty, 
                              duration_days, points, deadline, True))
        conn.commit()
        task_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        return task_id
    
    @staticmethod
    def get_all_active():
        """Get all active tasks with company details"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT t.*, u.name as company_name 
                  FROM tasks t 
                  JOIN users u ON t.company_id = u.id 
                  WHERE t.is_active = TRUE 
                  ORDER BY t.created_at DESC"""
        cursor.execute(query)
        tasks = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return tasks
    
    @staticmethod
    def get_by_company(company_id):
        """Get tasks by company ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM tasks WHERE company_id = %s ORDER BY created_at DESC"
        cursor.execute(query, (company_id,))
        tasks = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return tasks
    
    @staticmethod
    def get_by_id(task_id):
        """Get task by ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT t.*, u.name as company_name 
                  FROM tasks t 
                  JOIN users u ON t.company_id = u.id 
                  WHERE t.id = %s"""
        cursor.execute(query, (task_id,))
        task = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return task
    
    @staticmethod
    def update(task_id, **kwargs):
        """Update task details"""
        conn = current_app.db()
        cursor = conn.cursor()
        
        update_fields = []
        values = []
        for key, value in kwargs.items():
            update_fields.append(f"{key} = %s")
            values.append(value)
        
        values.append(task_id)
        query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = %s"
        cursor.execute(query, values)
        conn.commit()
        
        cursor.close()
        conn.close()
    
    @staticmethod
    def delete(task_id):
        """Delete a task"""
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "DELETE FROM tasks WHERE id = %s"
        cursor.execute(query, (task_id,))
        conn.commit()
        
        cursor.close()
        conn.close()

class Submission:
    """Submission model for task submissions"""
    
    @staticmethod
    def create(student_id, task_id, file_path=None, submission_text=None):
        """Create a new submission"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """INSERT INTO submissions (student_id, task_id, file_path, submission_text, status) 
                  VALUES (%s, %s, %s, %s, %s)"""
        cursor.execute(query, (student_id, task_id, file_path, submission_text, 'pending'))
        conn.commit()
        submission_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        return submission_id
    
    @staticmethod
    def get_by_student(student_id):
        """Get submissions by student ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT s.*, t.title as task_title, u.name as company_name 
                  FROM submissions s 
                  JOIN tasks t ON s.task_id = t.id 
                  JOIN users u ON t.company_id = u.id 
                  WHERE s.student_id = %s 
                  ORDER BY s.submitted_at DESC"""
        cursor.execute(query, (student_id,))
        submissions = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return submissions
    
    @staticmethod
    def get_by_task(task_id):
        """Get submissions by task ID for company evaluation"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT s.*, u.name as student_name 
                  FROM submissions s 
                  JOIN users u ON s.student_id = u.id 
                  WHERE s.task_id = %s 
                  ORDER BY s.submitted_at DESC"""
        cursor.execute(query, (task_id,))
        submissions = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return submissions
    
    @staticmethod
    def get_by_submission(submission_id):
        """Get a single submission by ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM submissions WHERE id = %s"
        cursor.execute(query, (submission_id,))
        submission = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return submission
    
    @staticmethod
    def update_status(submission_id, status):
        """Update submission status"""
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "UPDATE submissions SET status = %s, reviewed_at = %s WHERE id = %s"
        cursor.execute(query, (status, datetime.now(), submission_id))
        conn.commit()
        
        cursor.close()
        conn.close()

class JobOffer:
    """Job offer model for company-to-student offers"""

    @staticmethod
    def create(submission_id, company_id, student_id, message):
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "INSERT INTO job_offers (submission_id, company_id, student_id, message) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (submission_id, company_id, student_id, message))
        conn.commit()
        offer_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        return offer_id

    @staticmethod
    def get_by_submission(submission_id):
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM job_offers WHERE submission_id = %s ORDER BY created_at DESC"
        cursor.execute(query, (submission_id,))
        offers = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return offers

class Rating:
    """Rating model for evaluations"""
    
    @staticmethod
    def create(submission_id, company_id, rating, feedback, skill_score):
        """Create a new rating"""
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = """INSERT INTO ratings (submission_id, company_id, rating, feedback, skill_score) 
                  VALUES (%s, %s, %s, %s, %s)"""
        cursor.execute(query, (submission_id, company_id, rating, feedback, skill_score))
        conn.commit()
        
        cursor.close()
        conn.close()
    
    @staticmethod
    def get_by_submission(submission_id):
        """Get rating by submission ID"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM ratings WHERE submission_id = %s"
        cursor.execute(query, (submission_id,))
        rating = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return rating
    
    @staticmethod
    def get_student_ratings(student_id):
        """Get all ratings for a student"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = """SELECT r.*, s.task_id, t.title as task_title 
                  FROM ratings r 
                  JOIN submissions s ON r.submission_id = s.id 
                  JOIN tasks t ON s.task_id = t.id 
                  WHERE s.student_id = %s 
                  ORDER BY r.created_at DESC"""
        cursor.execute(query, (student_id,))
        ratings = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return ratings

class SkillProfile:
    """Skill profile model for verified skills"""
    
    @staticmethod
    def update_or_create(student_id):
        """Update or create skill profile based on evaluations"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        # Get all ratings for the student
        ratings = Rating.get_student_ratings(student_id)
        
        if not ratings:
            return None
        
        # Calculate aggregate metrics
        total_rating = sum(r['rating'] for r in ratings)
        avg_rating = total_rating / len(ratings)
        total_points = sum(r['skill_score'] for r in ratings)
        completed_tasks = len(ratings)
        
        # Extract verified skills
        skills = []
        for rating in ratings:
            if rating['rating'] >= 4:  # Good performance threshold
                skills.append({
                    'task': rating['task_title'],
                    'score': rating['skill_score'],
                    'date': str(rating['created_at'])
                })
        
        # Check if profile exists
        query = "SELECT * FROM skill_profiles WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        profile = cursor.fetchone()
        
        if profile:
            # Update existing profile
            query = """UPDATE skill_profiles 
                      SET overall_rating = %s, completed_tasks = %s, total_points = %s, 
                          skills_verified = %s, last_updated = %s 
                      WHERE student_id = %s"""
            cursor.execute(query, (avg_rating, completed_tasks, total_points, 
                                  json.dumps(skills), datetime.now(), student_id))
        else:
            # Create new profile
            query = """INSERT INTO skill_profiles (student_id, overall_rating, completed_tasks, 
                      total_points, skills_verified, profile_created) 
                      VALUES (%s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (student_id, avg_rating, completed_tasks, 
                                  total_points, json.dumps(skills), datetime.now()))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {
            'student_id': student_id,
            'overall_rating': avg_rating,
            'completed_tasks': completed_tasks,
            'total_points': total_points,
            'skills_verified': skills
        }
    
    @staticmethod
    def get_by_student(student_id):
        """Get skill profile for a student"""
        conn = current_app.db()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM skill_profiles WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        profile = cursor.fetchone()
        
        if profile and profile['skills_verified']:
            profile['skills_verified'] = json.loads(profile['skills_verified'])
        
        cursor.close()
        conn.close()
        return profile