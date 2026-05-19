"""
Configuration module for EDtech application
Handles environment variables, database config, and security settings
"""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

class Config:
    """Base configuration class"""
    
    # Database configuration
    DB_TYPE = os.environ.get('DB_TYPE', 'sqlite')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'edtech')
    SQLITE_PATH = os.environ.get('SQLITE_PATH', os.path.join(BASE_DIR, 'database', 'edtech.db'))
    
    # Secret keys for security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    
    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # AES Encryption key (must be 32 bytes for AES-256)
    AES_ENCRYPTION_KEY = os.environ.get('AES_KEY', '32-byte-key-for-aes-256-encryption!').encode()[:32]
    
    # File upload configuration
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'zip', 'txt', 'py', 'js', 'html', 'css'}
    
    # Application configuration
    DEBUG = False
    TESTING = False
    
class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    MYSQL_HOST = 'localhost'
    
class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    # In production, ensure all secrets are set via environment variables
    
class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    MYSQL_DB = 'edtech_test'