from app import db
from datetime import datetime


class Category(db.Model):
    """Category model"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    color = db.Column(db.String(7))
    
    # Relationship
    tasks = db.relationship('Task', backref='category', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_tasks=False):
        data = {
            'id': self.id,
            'name': self.name,
            'color': self.color,
        }
        if include_tasks:
            data['tasks'] = [task.to_dict(include_category=False) for task in self.tasks]
        else:
            data['task_count'] = len(self.tasks)
        return data


class Task(db.Model):
    """Task model"""
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    completed = db.Column(db.Boolean, default=False)
    due_date = db.Column(db.DateTime)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_category=True):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'completed': self.completed,
            'due_date': self.due_date.isoformat() + 'Z' if self.due_date else None,
            'category_id': self.category_id,
            'created_at': self.created_at.isoformat() + 'Z',
            'updated_at': self.updated_at.isoformat() + 'Z',
        }
        if include_category and self.category:
            data['category'] = {
                'id': self.category.id,
                'name': self.category.name,
                'color': self.category.color
            }
        return data
