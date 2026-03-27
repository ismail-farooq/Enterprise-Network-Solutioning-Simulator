# app/__init__.py
from flask import Flask
from flask_cors import CORS
import logging
import os

def create_app(config_name=None):
    app = Flask(__name__)
    CORS(app)
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-prod')
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['REPORT_FOLDER'] = 'reports'
    
    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REPORT_FOLDER'], exist_ok=True)
    os.makedirs('ansible/playbooks', exist_ok=True)
    os.makedirs('ansible/inventory', exist_ok=True)
    
    # Register blueprints
    from app.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    
    return app