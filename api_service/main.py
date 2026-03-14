from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Optional, Set
import uuid
import json
import asyncio
from datetime import datetime
import redis.asyncio as aioredis
import os

from common.database import get_db, engine, Base
from common.models import Job, JobStatus
from common.worker import celery_app
from common.tasks import process_task
from pydantic import BaseModel
from common.logging import setup_logging
from fastapi.middleware.cors import CORSMiddleware

logger = setup_logging("api-service")

# Create tables if they don't exist (In production, use Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Taskforge API Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception:
                self.active_connections.remove(connection)

manager = ConnectionManager()
redis_client = aioredis.from_url(os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"))

@app.on_event("startup")
async def startup_event():
    # Start Redis Subscriber for real-time job updates
    async def redis_listener():
        pubsub = redis_client.pubsub()
        await pubsub.subscribe("job_updates")
        async for message in pubsub.listen():
            if message["type"] == "message":
                await manager.broadcast(message["data"].decode())
    
    asyncio.create_task(redis_listener())

# Pydantic Schemas
class JobCreate(BaseModel):
    type: str
    payload: Optional[dict] = None
    priority: int = 0

class JobResponse(BaseModel):
    id: str
    type: str
    status: str
    payload: Optional[dict] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

@app.get("/")
def health_check():
    return {"status": "ok", "service": "api-service"}

@app.post("/jobs", response_model=JobResponse, status_code=201)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    job_id = str(uuid.uuid4())
    
    # Store in database
    db_job = Job(
        id=job_id,
        type=job_in.type,
        status=JobStatus.QUEUED.value,
        payload=job_in.payload,
        priority=job_in.priority
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    # Dispatch to Celery with Priority Routing
    queue = "high_priority" if job_in.priority > 0 else "default"
    process_task.apply_async(args=[job_id, job_in.type, job_in.payload], queue=queue)
    
    return db_job

@app.get("/jobs", response_model=List[JobResponse])
def list_jobs(
    status: Optional[str] = None, 
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    query = db.query(Job)
    if status:
        query = query.filter(Job.status == status)
    
    jobs = query.order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    return jobs

@app.get("/jobs/{job_id}", response_model=JobResponse)
def get_job_status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.delete("/jobs/{job_id}")
def cancel_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # In a real system, we'd revoke the task in Celery
    # celery_app.control.revoke(task_id, terminate=True)
    # But for simplicity here, we just mark it as cancelled in DB
    job.status = JobStatus.CANCELLED.value
    db.commit()
    
    return {"status": "cancelled", "id": job_id}

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Job).count()
    completed = db.query(Job).filter(Job.status == JobStatus.COMPLETED.value).count()
    failed = db.query(Job).filter(Job.status == JobStatus.FAILED.value).count()
    queued = db.query(Job).filter(Job.status == JobStatus.QUEUED.value).count()
    running = db.query(Job).filter(Job.status == JobStatus.RUNNING.value).count()
    
    return {
        "total": total,
        "completed": completed,
        "failed": failed,
        "queued": queued,
        "running": running
    }

# --- Module 2: WebSockets ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text() # Keep connection alive
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# --- Module 7: Admin Operations ---
@app.post("/admin/flush-queue")
def flush_queue():
    """Clears all pending jobs in Redis queue"""
    logger.info("Admin flushing celery queue")
    celery_app.control.purge()
    return {"message": "Queue purged successfully"}

@app.post("/admin/retry-failed")
def retry_failed_jobs(db: Session = Depends(get_db)):
    """Retries all failed jobs"""
    failed_jobs = db.query(Job).filter(Job.status == JobStatus.FAILED.value).all()
    count = 0
    for job in failed_jobs:
        job.status = JobStatus.QUEUED.value
        db.commit()
        queue = "high_priority" if job.priority > 0 else "default"
        process_task.apply_async(args=[job.id, job.type, job.payload], queue=queue)
        count += 1
    return {"message": f"Retrying {count} failed jobs"}

@app.get("/admin/analytics")
def get_analytics(db: Session = Depends(get_db)):
    """Advanced Module 6: Analytical Data"""
    # Average completion time for last 100 jobs
    # Query success rate per job type
    pass # Potential implementation area
