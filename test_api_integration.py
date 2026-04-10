"""
Comprehensive API integration tests
Tests actual API endpoints with realistic workflows
"""
import sys
import os
import json

sys.path.insert(0, '/Users/tubaltheodros/Developer/BackEnd/assignment-2-tubaltheodros')
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'


def test_full_workflow():
    """Test complete API workflow: create category, create task, update task, delete"""
    print("\n" + "="*60)
    print("API INTEGRATION TESTS")
    print("="*60)
    
    from app import create_app
    
    app = create_app()
    client = app.test_client()
    
    print("\nTesting Category Endpoints")
    print("-" * 40)
    
    # POST /categories - Create a work category
    print("Creating 'Work' category...")
    resp = client.post('/categories', 
        json={'name': 'Work', 'color': '#FF5733'}
    )
    print(f"Status: {resp.status_code}")
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    category_data = resp.get_json()['category']
    category_id = category_data['id']
    print(f"Created category ID: {category_id}")
    
    # POST /categories - Create another category
    print("Creating 'Personal' category...")
    resp = client.post('/categories', 
        json={'name': 'Personal', 'color': '#33FF57'}
    )
    assert resp.status_code == 201
    print("Category created")
    
    # GET /categories - List all categories
    print("Listing all categories...")
    resp = client.get('/categories')
    assert resp.status_code == 200
    categories = resp.get_json()['categories']
    print(f"Found {len(categories)} categories")
    assert len(categories) == 2
    for cat in categories:
        print(f"  - {cat['name']}: {cat['task_count']} tasks")
    
    # GET /categories/:id - Get single category
    print(f"Getting category {category_id}...")
    resp = client.get(f'/categories/{category_id}')
    assert resp.status_code == 200
    cat_detail = resp.get_json()
    print(f"Category '{cat_detail['name']}' retrieved")
    
    print("\nTesting Task Endpoints")
    print("-" * 40)
    
    # POST /tasks - Create tasks
    print("Creating tasks...")
    tasks_created = []
    
    task1_resp = client.post('/tasks',
        json={
            'title': 'Finish project',
            'description': 'Complete the API assignment',
            'category_id': category_id,
            'completed': False
        }
    )
    assert task1_resp.status_code == 201
    task1_data = task1_resp.get_json()['task']
    task1_id = task1_data['id']
    tasks_created.append(task1_id)
    print(f"Task 1 created (ID: {task1_id})")
    print(f"  Title: {task1_data['title']}")
    notification_queued = task1_resp.get_json().get('notification_queued', task1_data.get('notification_queued', False))
    print(f"  Notification queued: {notification_queued}")
    
    task2_resp = client.post('/tasks',
        json={
            'title': 'Review code',
            'description': 'Code review for the module',
            'category_id': category_id
        }
    )
    assert task2_resp.status_code == 201
    task2_id = task2_resp.get_json()['task']['id']
    tasks_created.append(task2_id)
    print(f"Task 2 created (ID: {task2_id})")
    
    # GET /tasks - List all tasks
    print("Listing all tasks...")
    resp = client.get('/tasks')
    assert resp.status_code == 200
    all_tasks = resp.get_json()['tasks']
    print(f"Total tasks: {len(all_tasks)}")
    
    # GET /tasks?completed=false - Filter by status
    print("Filtering incomplete tasks...")
    resp = client.get('/tasks?completed=false')
    assert resp.status_code == 200
    incomplete_tasks = resp.get_json()['tasks']
    print(f"Incomplete tasks: {len(incomplete_tasks)}")
    
    # GET /tasks/:id - Get single task
    print(f"Getting task {task1_id}...")
    resp = client.get(f'/tasks/{task1_id}')
    assert resp.status_code == 200
    task_detail = resp.get_json()['task']
    print(f"Task retrieved: '{task_detail['title']}'")
    print(f"  Category: {task_detail['category']['name']}")
    
    # PUT /tasks/:id - Update task
    print(f"Updating task {task1_id} (mark complete)...")
    resp = client.put(f'/tasks/{task1_id}',
        json={'completed': True}
    )
    assert resp.status_code == 200
    updated_task = resp.get_json()['task']
    print("Task updated")
    print(f"  Completed: {updated_task['completed']}")
    
    print("\nTesting Error Handling")
    print("-" * 40)
    
    # Test 404 - Get non-existent task
    print("Testing 404 on non-existent task...")
    resp = client.get('/tasks/9999')
    assert resp.status_code == 404
    print(f"Correct 404 response: {resp.get_json()['error']}")
    
    # Test 400 - Validation error (title too long)
    print("Testing validation error (title > 100 chars)...")
    resp = client.post('/tasks',
        json={'title': 'x' * 101}
    )
    assert resp.status_code == 400
    errors = resp.get_json()['errors']
    print(f"Validation error caught: {list(errors.keys())}")
    
    # Test 400 - Duplicate category name
    print("Testing duplicate category name...")
    resp = client.post('/categories',
        json={'name': 'Work', 'color': '#000000'}
    )
    assert resp.status_code == 400
    print("Duplicate name rejected")
    
    # Test 400 - Invalid hex color
    print("Testing invalid hex color...")
    resp = client.post('/categories',
        json={'name': 'Test', 'color': 'not-a-color'}
    )
    assert resp.status_code == 400
    print("Invalid color rejected")
    
    print("\nTesting Task-Category Relationship")
    print("-" * 40)
    
    # Get category with tasks
    print(f"Getting category {category_id} with all its tasks...")
    resp = client.get(f'/categories/{category_id}')
    assert resp.status_code == 200
    cat_with_tasks = resp.get_json()
    tasks_in_cat = cat_with_tasks.get('tasks', [])
    print(f"Category has {len(tasks_in_cat)} tasks")
    for task in tasks_in_cat:
        print(f"  - {task['title']} (completed: {task['completed']})")
    
    print("\nTesting Delete Operations")
    print("-" * 40)
    
    # Delete a task
    print(f"Deleting task {task2_id}...")
    resp = client.delete(f'/tasks/{task2_id}')
    assert resp.status_code == 200
    print(f"Task deleted: {resp.get_json()['message']}")
    
    # Verify task is deleted
    resp = client.get(f'/tasks/{task2_id}')
    assert resp.status_code == 404
    print("Confirmed task no longer exists")
    
    # Try to delete category with tasks (should fail)
    print(f"Attempting to delete category with {len(tasks_in_cat)} task...")
    resp = client.delete(f'/categories/{category_id}')
    assert resp.status_code == 400
    print(f"Correctly blocked: {resp.get_json()['error']}")
    
    # Delete all tasks first
    print("Deleting remaining task...")
    resp = client.delete(f'/tasks/{task1_id}')
    assert resp.status_code == 200
    print("Task deleted")
    
    # Now category should be deleteable
    print(f"Deleting empty category {category_id}...")
    resp = client.delete(f'/categories/{category_id}')
    assert resp.status_code == 200
    print(f"Empty category deleted: {resp.get_json()['message']}")
    
    print("\n" + "="*60)
    print("ALL API INTEGRATION TESTS PASSED")
    print("="*60)
    return True


if __name__ == '__main__':
    try:
        test_full_workflow()
        sys.exit(0)
    except AssertionError as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
