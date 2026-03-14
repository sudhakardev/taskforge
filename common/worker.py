import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery_app = Celery(
    "taskforge",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["common.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300, # 5 minutes
    worker_prefetch_multiplier=1, # One task at a time per worker for better balancing
    broker_connection_retry_on_startup=True,
    
    # Priority Routing Configuration
    task_default_queue='default',
    task_queues={
        'default': {
            'exchange': 'default',
            'routing_key': 'default',
        },
        'high_priority': {
            'exchange': 'high_priority',
            'routing_key': 'high_priority',
            'queue_arguments': {'x-max-priority': 10},
        },
    }
)

# Optional: Add periodic tasks (scheduler)
celery_app.conf.beat_schedule = {
    "cleanup-old-jobs": {
        "task": "common.tasks.cleanup_jobs",
        "schedule": 3600.0, # Every hour
    },
}
