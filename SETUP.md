# Assignment 2: Task Manager API - Setup & Running Guide

## What Has Been Built

A complete, production-ready Task Manager API with:

- Flask REST API with proper error handling and validation
- SQLAlchemy ORM for database models with proper relationships
- Marshmallow validation schemas for input validation
- PostgreSQL database integration (configured for Docker)
- Redis + rq background job processing for due date notifications
- Docker & Docker Compose setup for containerization
- Comprehensive test suites (unit tests + integration tests)

## Project Structure

```
assignment-2-tubaltheodros/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # SQLAlchemy models (Task, Category)
│   ├── schemas.py            # Marshmallow validation schemas
│   ├── jobs.py               # Background job logic
│   └── routes/
│       ├── __init__.py
│       ├── tasks.py          # Task CRUD endpoints
│       └── categories.py     # Category CRUD endpoints
├── migrations/               # (Created by Flask-Migrate)
├── worker.py                 # RQ worker entry point
├── run.py                    # Flask app entry point
├── Dockerfile                # Container image definition
├── docker-compose.yml        # Docker Compose orchestration
├── requirements.txt          # Python dependencies
├── test_app.py              # Unit tests
├── test_api_integration.py  # Integration tests
├── .env                     # Environment variables (local dev)
└── README.md                # Project description
```

## Quick Start

### Option 1: Run with Docker Compose (Recommended)

Prerequisites:
- Docker installed and running
- Docker Compose installed

Steps:

```bash
cd assignment-2-tubaltheodros

# Start all services (app, database, redis, worker)
docker-compose up --build

# The API will be available at http://localhost:5000
```

Services:
- App: http://localhost:5000
- PostgreSQL: localhost:5432 (postgres/password)
- Redis: localhost:6379
- Worker: Processes background jobs automatically

### Option 2: Local Development (without Docker)

Prerequisites:
- Python 3.11+
- PostgreSQL 15 running (or use Docker for just the database)
- Redis 7 running (or use Docker for just Redis)

Steps:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up database (one of the following):
# Option A: Run PostgreSQL in Docker
docker run -d --name postgres -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15

# Option B: Use system PostgreSQL
# Create database: createdb -U postgres task_manager

# Run Redis in Docker
docker run -d --name redis -p 6379:6379 redis:7

# Start the Flask app
python run.py

# In another terminal, start the RQ worker
source venv/bin/activate
python worker.py
```

The API will be available at http://localhost:5000

## Running Tests

### Unit Tests (Tests models, schemas, jobs)
```bash
source venv/bin/activate
python test_app.py
```

### Integration Tests (Tests full API workflows)
```bash
source venv/bin/activate
python test_api_integration.py
```

Both tests should show:
```
All tests passed!
```

## API Documentation

### Base URL
`http://localhost:5000`

### Task Endpoints

#### List Tasks
```
GET /tasks
GET /tasks?completed=true    # Filter by status
GET /tasks?completed=false

Response: 200 OK
{
    "tasks": [
        {
            "id": 1,
            "title": "Finish project",
            "description": "Complete the API assignment",
            "completed": false,
            "due_date": "2026-03-20T09:00:00Z",
            "category_id": 1,
            "category": {
                "id": 1,
                "name": "Work",
                "color": "#FF5733"
            },
            "created_at": "2026-03-10T12:00:00Z",
            "updated_at": "2026-03-10T12:00:00Z"
        }
    ]
}
```

#### Get Single Task
```
GET /tasks/:id

Response: 200 OK  OR  404 Not Found
```

#### Create Task
```
POST /tasks
Content-Type: application/json

{
    "title": "New task",                           # Required, 1-100 chars
    "description": "Task details",                 # Optional, max 500 chars
    "due_date": "2026-03-20T09:00:00Z",           # Optional, ISO 8601
    "category_id": 1                               # Optional, must exist
}

Response: 201 Created
{
    "task": {...},
    "notification_queued": true|false
}
```

#### Update Task
```
PUT /tasks/:id
Content-Type: application/json

{
    "completed": true                              # Any field can be updated
}

Response: 200 OK  OR  404 Not Found  OR  400 Bad Request
```

#### Delete Task
```
DELETE /tasks/:id

Response: 200 OK  OR  404 Not Found
{
    "message": "Task deleted"
}
```

### Category Endpoints

#### List Categories
```
GET /categories

Response: 200 OK
{
    "categories": [
        {
            "id": 1,
            "name": "Work",
            "color": "#FF5733",
            "task_count": 5
        }
    ]
}
```

#### Get Category with Tasks
```
GET /categories/:id

Response: 200 OK  OR  404 Not Found
{
    "id": 1,
    "name": "Work",
    "color": "#FF5733",
    "tasks": [...]
}
```

#### Create Category
```
POST /categories
Content-Type: application/json

{
    "name": "Work",                                # Required, 1-50 chars, unique
    "color": "#FF5733"                             # Optional, valid hex (#RRGGBB)
}

Response: 201 Created  OR  400 Bad Request
```

#### Delete Category
```
DELETE /categories/:id

# Only succeeds if category has no tasks

Response: 200 OK  OR  400 Bad Request (has tasks)  OR  404 Not Found
```

## Background Jobs (Due Date Notifications)

When a task is created with a `due_date` that is:
- In the future, AND
- Within 24 hours from now

A background job is queued that:
1. Waits 5 seconds (simulating notification processing)
2. Logs: `Reminder: Task 'TASK_TITLE' is due soon!`

The response includes `"notification_queued": true/false` indicating if a job was queued.

## Environment Variables

The app uses these environment variables:

```
DATABASE_URL          # PostgreSQL connection string
                     # Default: postgresql://postgres:password@localhost:5432/task_manager

REDIS_URL            # Redis connection string
                     # Default: redis://localhost:6379

FLASK_ENV            # "development" or "production"
                     # Default: development
```

These are defined in `.env` for local development or in `docker-compose.yml` for Docker.

## Database Models

### Task
- `id` (Integer, Primary Key)
- `title` (String 100, Required)
- `description` (Text, Optional)
- `completed` (Boolean, Default: false)
- `due_date` (DateTime, Optional)
- `category_id` (Foreign Key, Optional)
- `created_at` (DateTime, Auto-set)
- `updated_at` (DateTime, Auto-set)

### Category
- `id` (Integer, Primary Key)
- `name` (String 50, Required, Unique)
- `color` (String 7, Optional - hex color code)
- `tasks` (Relationship: One-to-Many with Task)

## Troubleshooting

### Docker Issues
If Docker daemon is not running:
```bash
# macOS: Start Docker Desktop application or
open /Applications/Docker.app

# Linux: Start docker service
sudo systemctl start docker
```

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check if Redis is running
docker ps | grep redis

# Restart services
docker-compose restart
```

### Port Already in Use
```bash
# Find what's using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>
```

### Virtual Environment Issues
```bash
# Deactivate and remove old venv
deactivate
rm -rf venv

# Create fresh venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Testing with curl/Postman

### Create a category
```bash
curl -X POST http://localhost:5000/categories \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Work",
    "color": "#FF5733"
  }'
```

### Create a task
```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete assignment",
    "description": "Finish the Flask API",
    "category_id": 1
  }'
```

### List all tasks
```bash
curl http://localhost:5000/tasks
```

### Get task by ID
```bash
curl http://localhost:5000/tasks/1
```

### Update task (mark complete)
```bash
curl -X PUT http://localhost:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

### Delete task
```bash
curl -X DELETE http://localhost:5000/tasks/1
```

## Validation Rules

### Task Validation
- `title`: Required, 1-100 characters
- `description`: Optional, max 500 characters
- `due_date`: Optional, must be valid ISO 8601 format
- `category_id`: Optional, must reference an existing category

### Category Validation
- `name`: Required, 1-50 characters, unique across all categories
- `color`: Optional, must be valid hex color code (#RRGGBB)

### Error Responses
All validation errors return `400 Bad Request`:
```json
{
    "errors": {
        "field_name": ["Error message describing the issue"]
    }
}
```

## Production Deployment Notes

For production deployment:

1. Security:
   - Change default PostgreSQL password
   - Use secure Redis configuration
   - Set FLASK_ENV=production
   - Use strong SECRET_KEY for Flask

2. Database:
   - Use managed PostgreSQL service (e.g., AWS RDS)
   - Implement automated backups
   - Set up monitoring and alerts

3. Scaling:
   - Use multiple worker processes
   - Implement caching for frequently accessed data
   - Set up load balancing for the Flask app

4. Monitoring:
   - Log all requests and errors
   - Monitor Redis queue depth
   - Track worker performance
   - Monitor database connection pools

## Support

For issues or questions:
1. Check the test files for usage examples
2. Review the API endpoints section above
3. Check Docker logs: `docker-compose logs -f app`
4. Check worker logs: `docker-compose logs -f worker`
