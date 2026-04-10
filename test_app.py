"""
Test script to verify the application structure and imports work correctly
"""
import sys
import os

# Add the project to the path
sys.path.insert(0, '/Users/tubaltheodros/Developer/BackEnd/assignment-2-tubaltheodros')

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from app import create_app, db
        print("App factory imports OK")
        
        from app.models import Task, Category
        print("Models import OK")
        
        from app.schemas import task_schema, category_schema
        print("Schemas import OK")
        
        from app.jobs import should_queue_notification, send_due_date_reminder
        print("Jobs import OK")
        
        from app.routes import tasks, categories
        print("Routes import OK")
        
        return True
    except Exception as e:
        print(f"Import error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_app_factory():
    """Test that the Flask app can be created"""
    print("\nTesting app factory...")
    try:
        # Set up test database
        os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
        
        from app import create_app
        app = create_app()
        print("App factory creates app successfully")
        
        # Test that app has the right blueprints
        blueprints = list(app.blueprints.keys())
        assert 'tasks' in blueprints, "tasks blueprint missing"
        assert 'categories' in blueprints, "categories blueprint missing"
        print("All blueprints registered correctly")
        
        return True
    except Exception as e:
        print(f"App factory error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_models():
    """Test that models can be created"""
    print("\nTesting models...")
    try:
        os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
        from app import create_app, db
        from app.models import Task, Category
        
        app = create_app()
        
        with app.app_context():
            # Create tables
            db.create_all()
            
            # Create a category
            cat = Category(name='Work', color='#FF0000')
            db.session.add(cat)
            db.session.commit()
            print("Category model works")
            
            # Create a task
            from datetime import datetime, timedelta
            due_date = datetime.utcnow() + timedelta(hours=10)
            task = Task(
                title='Test Task',
                description='A test task',
                due_date=due_date,
                category_id=cat.id
            )
            db.session.add(task)
            db.session.commit()
            print("Task model works")
            
            # Test to_dict
            task_dict = task.to_dict()
            assert task_dict['title'] == 'Test Task'
            assert task_dict['category_id'] == cat.id
            print("Model to_dict() works")
            
            return True
    except Exception as e:
        print(f"Models error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_schemas():
    """Test that schemas validate correctly"""
    print("\nTesting schemas...")
    try:
        os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
        from app import create_app
        from app.schemas import task_schema, category_schema
        from marshmallow import ValidationError
        
        app = create_app()
        
        with app.app_context():
            # Test valid category
            valid_cat = {'name': 'Work', 'color': '#FF0000'}
            result = category_schema.load(valid_cat)
            assert result['name'] == 'Work'
            print("Category schema validates valid data")
            
            # Test invalid category (no name)
            try:
                category_schema.load({})
                print("Error: Category schema should reject missing name")
                return False
            except ValidationError:
                print("Category schema rejects missing name")
            
            # Test invalid hex color
            try:
                category_schema.load({'name': 'Test', 'color': 'not-a-color'})
                print("Error: Category schema should reject invalid color")
                return False
            except ValidationError:
                print("Category schema rejects invalid hex color")
            
            # Test valid task
            valid_task = {
                'title': 'My Task',
                'description': 'Description',
                'completed': False
            }
            result = task_schema.load(valid_task)
            assert result['title'] == 'My Task'
            print("Task schema validates valid data")
            
            # Test task validation - title too long
            try:
                task_schema.load({'title': 'x' * 101})
                print("Error: Task schema should reject title > 100 chars")
                return False
            except ValidationError:
                print("Task schema rejects title > 100 chars")
            
            # Test task validation - description too long
            try:
                task_schema.load({'title': 'Valid', 'description': 'x' * 501})
                print("Error: Task schema should reject description > 500 chars")
                return False
            except ValidationError:
                print("Task schema rejects description > 500 chars")
            
            return True
    except Exception as e:
        print(f"Schemas error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_notification_logic():
    """Test the notification queue decision logic"""
    print("\nTesting notification logic...")
    try:
        from app.jobs import should_queue_notification
        from datetime import datetime, timedelta
        
        now = datetime.utcnow()
        
        # Test: no due date
        assert not should_queue_notification(None)
        print("No notification for missing due_date")
        
        # Test: due date in the past
        past = now - timedelta(hours=1)
        assert not should_queue_notification(past)
        print("No notification for past due_date")
        
        # Test: due date > 24 hours away
        future_far = now + timedelta(hours=25)
        assert not should_queue_notification(future_far)
        print("No notification for due_date > 24 hours away")
        
        # Test: due date within 24 hours (10 hours)
        future_soon = now + timedelta(hours=10)
        assert should_queue_notification(future_soon)
        print("Notification queued for due_date within 24 hours")
        
        # Test: due date in 23 hours
        future_23 = now + timedelta(hours=23)
        assert should_queue_notification(future_23)
        print("Notification queued for due_date in 23 hours")
        
        # Test: due date at 24 hours boundary with small buffer to account for micro-second differences
        future_24_plus_tiny = now + timedelta(hours=24, seconds=1)
        assert not should_queue_notification(future_24_plus_tiny)
        print("No notification for due_date at/beyond 24 hour boundary")
        
        return True
    except Exception as e:
        print(f"Notification logic error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_routes():
    """Test that API routes are registered"""
    print("\nTesting API routes...")
    try:
        os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
        from app import create_app
        
        app = create_app()
        client = app.test_client()
        
        # Test that routes exist (will return 405 Method Not Allowed or 404/200)
        # GET /tasks
        resp = client.get('/tasks')
        assert resp.status_code in [200, 500], f"Unexpected status code: {resp.status_code}"
        print("GET /tasks route exists")
        
        # GET /categories
        resp = client.get('/categories')
        assert resp.status_code in [200, 500], f"Unexpected status code: {resp.status_code}"
        print("GET /categories route exists")
        
        # POST /tasks with proper JSON headers (should fail validation with 400)
        resp = client.post('/tasks', json={})
        assert resp.status_code in [400, 500], f"Expected error status, got: {resp.status_code}"
        print("POST /tasks route exists")
        
        return True
    except Exception as e:
        print(f"Routes error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    tests = [
        test_imports,
        test_app_factory,
        test_models,
        test_schemas,
        test_notification_logic,
        test_api_routes,
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"\n✗ Test {test.__name__} failed with exception: {e}")
            results.append(False)
    
    print("\n" + "="*60)
    passed = sum(results)
    total = len(results)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("All tests passed!")
        sys.exit(0)
    else:
        print("Some tests failed")
        sys.exit(1)
