-- EDtech Database Schema
-- Created for EDTECH Secure Requirement Platform

CREATE DATABASE IF NOT EXISTS edtech;
USE edtech;

-- Users table with role-based authentication
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL, -- Hashed password
    role ENUM('student', 'company', 'admin') DEFAULT 'student',
    is_verified BOOLEAN DEFAULT FALSE,
    encrypted_data TEXT, -- AES encrypted sensitive information
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role)
);

-- Company profiles (additional details for companies)
CREATE TABLE company_profiles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    industry VARCHAR(100),
    description TEXT,
    website VARCHAR(255),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Student profiles (additional details for students)
CREATE TABLE student_profiles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    university VARCHAR(200),
    major VARCHAR(100),
    graduation_year INT,
    skills TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Tasks posted by companies
CREATE TABLE tasks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    company_id INT NOT NULL,
    category VARCHAR(100),
    difficulty ENUM('beginner', 'intermediate', 'advanced') DEFAULT 'beginner',
    duration_days INT DEFAULT 7,
    points INT DEFAULT 100,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deadline DATE,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_company (company_id),
    INDEX idx_active (is_active)
);

-- Task submissions by students
CREATE TABLE submissions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    task_id INT NOT NULL,
    file_path VARCHAR(500),
    submission_text TEXT,
    status ENUM('pending', 'approved', 'rejected', 'needs_revision') DEFAULT 'pending',
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP NULL,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    INDEX idx_student (student_id),
    INDEX idx_task (task_id),
    INDEX idx_status (status)
);

-- Job offers sent by companies to students
CREATE TABLE job_offers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    submission_id INT NOT NULL,
    company_id INT NOT NULL,
    student_id INT NOT NULL,
    message TEXT NOT NULL,
    status ENUM('sent', 'accepted', 'rejected') DEFAULT 'sent',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_submission (submission_id),
    INDEX idx_company (company_id),
    INDEX idx_student (student_id)
);

-- Ratings and evaluations
CREATE TABLE ratings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    submission_id INT NOT NULL,
    company_id INT NOT NULL,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    skill_score INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_submission (submission_id)
);

-- Skill profiles (aggregated from evaluations)
CREATE TABLE skill_profiles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT UNIQUE NOT NULL,
    overall_rating DECIMAL(3,2) DEFAULT 0,
    completed_tasks INT DEFAULT 0,
    total_points INT DEFAULT 0,
    skills_verified JSON, -- Stores verified skills as JSON
    profile_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_student (student_id)
);

-- Audit log for security
CREATE TABLE audit_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    action VARCHAR(100),
    ip_address VARCHAR(45),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Insert sample data
INSERT INTO users (name, email, password, role, is_verified) VALUES
('Admin User', 'admin@edtech.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'admin', TRUE),
('Tech Corp', 'hr@techcorp.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'company', TRUE),
('John Student', 'john@student.com', 'pbkdf2:sha256:600000$ch0Ik2XIsXPKPnCB$344d64d98827f620f447bb805e8ebc1bf0f4c5f8530ce038769f1b5c803127d2', 'student', TRUE);

-- Insert sample company profile
INSERT INTO company_profiles (user_id, company_name, industry, description) VALUES
(2, 'Tech Corp Solutions', 'Software Development', 'Leading tech company specializing in web and mobile applications');

-- Insert sample student profile
INSERT INTO student_profiles (user_id, university, major, graduation_year) VALUES
(3, 'MIT University', 'Computer Science', 2025);

-- Insert sample task
INSERT INTO tasks (title, description, company_id, category, difficulty, duration_days, points) VALUES
('Build REST API with Flask', 'Create a RESTful API using Flask framework with JWT authentication', 2, 'Backend Development', 'intermediate', 7, 100);
