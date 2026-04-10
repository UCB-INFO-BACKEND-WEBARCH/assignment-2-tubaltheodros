from flask import Blueprint, request, jsonify
from app import db
from app.models import Category, Task
from app.schemas import category_schema, categories_schema
from marshmallow import ValidationError

bp = Blueprint('categories', __name__, url_prefix='/categories')


@bp.route('', methods=['GET'])
def get_categories():
    """GET /categories - Returns all categories with task counts"""
    categories = Category.query.all()
    return jsonify({'categories': [cat.to_dict() for cat in categories]}), 200


@bp.route('/<int:category_id>', methods=['GET'])
def get_category(category_id):
    """GET /categories/:id - Returns a single category with its tasks"""
    category = Category.query.get(category_id)
    
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    return jsonify(category.to_dict(include_tasks=True)), 200


@bp.route('', methods=['POST'])
def create_category():
    """POST /categories - Creates a new category"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    # Validate data
    try:
        validated_data = category_schema.load(data)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Create category
    category = Category(
        name=validated_data['name'],
        color=validated_data.get('color')
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({'category': category.to_dict()}), 201


@bp.route('/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """DELETE /categories/:id - Deletes a category (only if it has no tasks)"""
    category = Category.query.get(category_id)
    
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    # Check if category has tasks
    if len(category.tasks) > 0:
        return jsonify({
            'error': 'Cannot delete category with existing tasks. Move or delete tasks first.'
        }), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'message': 'Category deleted'}), 200
