from fastapi import FastAPI, Depends, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from common.database import get_db
from common.models import Job, JobStatus
from typing import List
import os

app = FastAPI(title="Taskforge Dashboard Service")
# Get absolute path to templates directory
base_dir = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(base_dir, "templates"))

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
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

@app.get("/api/recent-jobs")
async def get_recent_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).limit(15).all()
    return [{"id": j.id, "type": j.type, "status": j.status} for j in jobs]
