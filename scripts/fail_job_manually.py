from common.database import SessionLocal
from common.models import Job, JobStatus

db = SessionLocal()
# Grab the most recent job and mark it failed
job = db.query(Job).order_by(Job.created_at.desc()).first()
if job:
    print(f"Failing job {job.id} manually for testing.")
    job.status = JobStatus.FAILED.value
    db.commit()
db.close()
