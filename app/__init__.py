from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    database_url = os.getenv(
        'DATABASE_URL',
        'postgresql+psycopg://postgres:password@localhost:5432/task_manager'
    )
    # Support both postgresql:// and postgresql+psycopg:// formats
    if database_url.startswith('postgresql://'):
        database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints
    from app.routes import tasks, categories
    app.register_blueprint(tasks.bp)
    app.register_blueprint(categories.bp)
    
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
    
    return app
