from marshmallow import Schema, fields, validate, validates_schema, post_load, ValidationError
from app.models import Category


class CategorySchema(Schema):
    """Schema for Category validation"""
    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=50),
        error_messages={'required': 'Name is required.'}
    )
    color = fields.String(
        allow_none=True,
        validate=validate.Regexp(r'^#[0-9A-Fa-f]{6}$', error='Color must be a valid hex code (#RRGGBB).')
    )
    task_count = fields.Integer(dump_only=True)
    tasks = fields.List(fields.Nested('TaskSchema', exclude=['category']), dump_only=True)
    
    @validates_schema
    def validate_unique_name(self, data, **kwargs):
        """Check if category name is unique (excluding self in updates)"""
        if 'name' in data:
            existing = Category.query.filter_by(name=data['name']).first()
            if existing:
                raise ValidationError({'name': 'Category with this name already exists.'})


class TaskSchema(Schema):
    """Schema for Task validation"""
    id = fields.Integer(dump_only=True)
    title = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100),
        error_messages={'required': 'Title is required.'}
    )
    description = fields.String(
        allow_none=True,
        validate=validate.Length(max=500),
        error_messages={'max': 'Description must not exceed 500 characters.'}
    )
    completed = fields.Boolean(dump_default=False)
    due_date = fields.DateTime(
        allow_none=True,
        format='iso'
    )
    category_id = fields.Integer(allow_none=True)
    category = fields.Nested(CategorySchema, dump_only=True, only=['id', 'name', 'color'])
    created_at = fields.DateTime(dump_only=True, format='iso')
    updated_at = fields.DateTime(dump_only=True, format='iso')
    notification_queued = fields.Boolean(dump_only=True)
    
    @validates_schema
    def validate_category_exists(self, data, **kwargs):
        """Check if category exists"""
        if data.get('category_id'):
            category = Category.query.get(data['category_id'])
            if not category:
                raise ValidationError({'category_id': 'Category does not exist.'})


task_schema = TaskSchema()
tasks_schema = TaskSchema(many=True)
category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)
