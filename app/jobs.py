from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


def send_due_date_reminder(task_id, task_title):
    """
    Background job that sends a reminder for a task due soon.
    Simulates notification by logging.
    """
    import time
    time.sleep(5)  # Simulate work
    logger.info(f"Reminder: Task '{task_title}' is due soon!")
    return f"Reminder sent for task {task_id}"


def should_queue_notification(due_date):
    """
    Check if a notification should be queued for a given due_date.
    Returns True if:
    - due_date exists and is in the future
    - due_date is within 24 hours from now (strictly less than 24 hours)
    """
    if not due_date:
        return False
    
    now = datetime.utcnow()
    
    # Check if due_date is in the future
    if due_date <= now:
        return False
    
    # Check if due_date is within 24 hours (strictly less than)
    time_until_due = due_date - now
    if time_until_due < timedelta(hours=24):
        return True
    
    return False
