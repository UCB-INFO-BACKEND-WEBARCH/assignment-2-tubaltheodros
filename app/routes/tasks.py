from flask import Blueprint, request, jsonify
from app import db
from app.models import Task, Category
from app.schemas import task_schema, tasks_schema
from app.jobs import should_queue_notification, send_due_date_reminder
from marshmallow import ValidationError
from redis import Redis
from rq import Queue
import os
import logging

bp = Blueprint('tasks', __name__, url_prefix='/tasks')
logger = logging.getLogger(__name__)

# Connect to Redis for background jobs
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
redis_conn = Redis.from_url(redis_url)
queue = Queue(connection=redis_conn)


@bp.route('', methods=['GET'])
def get_tasks():
    """GET /tasks - Returns list of all tasks with optional filtering"""
    completed = request.args.get('completed')
    
    query = Task.query
    
    # Filter by completion status if provided
    if completed is not None:
        completed_bool = completed.lower() == 'true'
        query = query.filter_by(completed=completed_bool)
    
    tasks = query.all()
    return jsonify({'tasks': [task.to_dict() for task in tasks]}), 200


@bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """GET /tasks/:id - Returns a single task"""
    task = Task.query.get(task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify({'task': task.to_dict()}), 200


@bp.route('', methods=['POST'])
def create_task():
    """POST /tasks - Creates a new task with validation"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    # Validate data
    try:
        validated_data = task_schema.load(data)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Create task
    task = Task(
        title=validated_data['title'],
        description=validated_data.get('description'),
        due_date=validated_data.get('due_date'),
        category_id=validated_data.get('category_id')
    )
    
    db.session.add(task)
    db.session.commit()
    
    # Queue notification if needed
    notification_queued = False
    if should_queue_notification(task.due_date):
        try:
            queue.enqueue(send_due_date_reminder, task.id, task.title)
            notification_queued = True
        except Exception as e:
            logger.error(f"Failed to queue notification job: {e}")
    
    result = task.to_dict()
    result['notification_queued'] = notification_queued
    
    return jsonify({'task': result}), 201


@bp.route('/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """PUT /tasks/:id - Updates an existing task"""
    task = Task.query.get(task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    # Validate data (partial)
    try:
        validated_data = task_schema.load(data, partial=True)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Update fields
    if 'title' in validated_data:
        task.title = validated_data['title']
    if 'description' in validated_data:
        task.description = validated_data['description']
    if 'completed' in validated_data:
        task.completed = validated_data['completed']
    if 'due_date' in validated_data:
        task.due_date = validated_data['due_date']
    if 'category_id' in validated_data:
        task.category_id = validated_data['category_id']
    
    db.session.commit()
    
    result = task.to_dict()
    result['notification_queued'] = False  # No notification on update
    
    return jsonify({'task': result}), 200


@bp.route('/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """DELETE /tasks/:id - Deletes a task"""
    task = Task.query.get(task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted'}), 200
