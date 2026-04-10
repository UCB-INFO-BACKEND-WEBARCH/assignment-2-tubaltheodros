import os
import sys
import logging
from redis import Redis
from rq import Worker, Queue

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Connect to Redis
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
redis_conn = Redis.from_url(redis_url)

# Create queue and worker
queue = Queue(connection=redis_conn)
worker = Worker([queue], connection=redis_conn)

if __name__ == '__main__':
    logger.info('Starting RQ worker...')
    try:
        worker.work()
    except KeyboardInterrupt:
        logger.info('Worker shutting down...')
        sys.exit(0)
