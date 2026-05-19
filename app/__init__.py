import os
from flask import Flask, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from app.config import DevelopmentConfig
from app.db import get_db_connection
from app.auth import auth_bp
from app.admin import admin_bp
from app.tasks import tasks_bp
from app.submissions import submissions_bp
from app.evaluations import evaluations_bp


def create_app():
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), '..', 'static'), 
                template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'))
    app.config.from_object(DevelopmentConfig)
    app.url_map.strict_slashes = False

    CORS(app)
    JWTManager(app)

    app.db = lambda: get_db_connection(app)

    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(tasks_bp, url_prefix='/tasks')
    app.register_blueprint(submissions_bp, url_prefix='/submissions')
    app.register_blueprint(evaluations_bp, url_prefix='/evaluations')

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/register')
    def register_page():
        return render_template('register.html')

    @app.route('/student-dashboard')
    def student_dashboard_page():
        return render_template('student_dashboard.html')

    @app.route('/company-dashboard')
    def company_dashboard_page():
        return render_template('company_dashboard.html')

    @app.route('/admin-dashboard')
    def admin_dashboard_page():
        return render_template('admin_dashboard.html')

    return app
