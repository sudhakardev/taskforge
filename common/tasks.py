import time
import random
import uuid
from datetime import datetime
from celery import shared_task
from .database import SessionLocal
from .models import Job, JobStatus
from .logging import setup_logging
import os
import json
import redis

# Redis for real-time broadcasts
redis_client = redis.from_url(os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"))
logger = setup_logging("worker-service")

def update_job_status(job_id, status, result=None, error=None):
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = status.value
            if result:
                job.result = result
            if error:
                job.error = str(error)
            if status == JobStatus.COMPLETED or status == JobStatus.FAILED:
                job.completed_at = datetime.utcnow()
            db.commit()
            
            # Broadcast update via Redis
            redis_client.publish("job_updates", json.dumps({
                "job_id": job_id,
                "status": status.value,
                "type": job.type
            }))
    except Exception as e:
        logger.error(f"Failed to update job status: {e}")
        db.rollback()
    finally:
        db.close()

@shared_task(bind=True, max_retries=3)
def process_task(self, job_id, job_type, payload):
    logger.info(f"Processing task {job_id} of type {job_type}")
    
    # Update status to RUNNING
    update_job_status(job_id, JobStatus.RUNNING)
    
    try:
        # Simulate processing time
        processing_time = random.uniform(2, 10)
        
        if job_type == "image_processing":
            time.sleep(processing_time)
            result = {"status": "success", "processed_images": 5, "duration": processing_time}
            
        elif job_type == "ai_inference":
            time.sleep(processing_time * 1.5)
            result = {"status": "success", "prediction": "cat", "confidence": 0.98, "duration": processing_time * 1.5}
            
        elif job_type == "data_processing":
            time.sleep(processing_time * 0.5)
            result = {"status": "success", "rows_processed": 1000, "duration": processing_time * 0.5}
            
        elif job_type == "report_generation":
            time.sleep(processing_time * 2)
            result = {"status": "success", "report_url": f"https://storage.taskforge.com/reports/{uuid.uuid4()}.pdf"}
            
        else:
            raise ValueError(f"Unknown job type: {job_type}")

        # Simulate intermittent failures (5% chance)
        if random.random() < 0.05:
            raise Exception("Intermittent processing failure")

        update_job_status(job_id, JobStatus.COMPLETED, result=result)
        return result

    except Exception as exc:
        logger.error(f"Task {job_id} failed: {exc}")
        
        # Determine if we should retry
        if self.request.retries < self.max_retries:
            update_job_status(job_id, JobStatus.QUEUED, error=f"Retrying... {exc}")
            raise self.retry(exc=exc, countdown=10 * (self.request.retries + 1))
        else:
            update_job_status(job_id, JobStatus.FAILED, error=str(exc))
            raise exc

@shared_task(name="common.tasks.cleanup_jobs")
def cleanup_jobs():
    """Cleanup old completed/failed jobs logic could go here"""
    logger.info("Running scheduled cleanup task")
    return "Cleanup complete"
