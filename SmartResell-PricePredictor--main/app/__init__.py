from flask import Flask
import os

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Register blueprints/routes
    from app.routes import bp
    app.register_blueprint(bp)
    
    return app

