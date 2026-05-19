"""
Utility functions for encryption, logging, and helpers
"""

import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64
import hashlib
from flask import current_app
import mysql.connector
from datetime import datetime

def encrypt_data(data, key):
    """
    AES Encryption for sensitive data
    Uses AES-256-CBC mode
    """
    try:
        # Generate a random IV
        iv = os.urandom(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        
        # Pad the data to be multiple of 16 bytes
        padded_data = pad(data.encode('utf-8'), AES.block_size)
        encrypted = cipher.encrypt(padded_data)
        
        # Combine IV and encrypted data, then encode to base64
        encrypted_data = base64.b64encode(iv + encrypted).decode('utf-8')
        return encrypted_data
    except Exception as e:
        print(f"Encryption error: {e}")
        return None

def decrypt_data(encrypted_data, key):
    """
    AES Decryption for sensitive data
    """
    try:
        # Decode from base64
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        # Extract IV (first 16 bytes) and encrypted content
        iv = encrypted_bytes[:16]
        encrypted_content = encrypted_bytes[16:]
        
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted_padded = cipher.decrypt(encrypted_content)
        decrypted = unpad(decrypted_padded, AES.block_size)
        
        return decrypted.decode('utf-8')
    except Exception as e:
        print(f"Decryption error: {e}")
        return None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def log_activity(user_id, action, ip_address):
    """Log user activity for audit trail"""
    try:
        conn = current_app.db()
        cursor = conn.cursor()
        
        query = "INSERT INTO audit_log (user_id, action, ip_address, timestamp) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (user_id, action, ip_address, datetime.now()))
        conn.commit()
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Logging error: {e}")

def validate_input(data, required_fields):
    """Validate required fields in request data"""
    missing_fields = []
    for field in required_fields:
        if field not in data or not data[field]:
            missing_fields.append(field)
    
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    return True, "Valid"

def sanitize_input(text):
    """Basic input sanitization"""
    if not text:
        return text
    
    # Remove potentially dangerous characters
    import re
    text = re.sub(r'[<>]', '', text)
    text = text.strip()
    return text

def generate_skill_badge(skill_score):
    """Generate skill badge based on score"""
    if skill_score >= 90:
        return "Expert"
    elif skill_score >= 75:
        return "Advanced"
    elif skill_score >= 60:
        return "Intermediate"
    elif skill_score >= 40:
        return "Beginner"
    else:
        return "Learning"

def calculate_similarity_score(student_skills, task_requirements):
    """Calculate similarity between student skills and task requirements"""
    # Simple implementation - can be enhanced with NLP
    if not student_skills or not task_requirements:
        return 0
    
    student_skills_set = set(skill.lower() for skill in student_skills.split(','))
    task_skills_set = set(skill.lower() for skill in task_requirements.split(','))
    
    if not task_skills_set:
        return 0
    
    intersection = student_skills_set.intersection(task_skills_set)
    similarity = (len(intersection) / len(task_skills_set)) * 100
    
    return min(100, similarity)