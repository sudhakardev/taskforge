from locust import HttpUser, task, between
import random

class JobUser(HttpUser):
    wait_time = between(1, 5)
    
    @task
    def submit_job(self):
        job_types = ["image_processing", "ai_inference", "data_processing", "report_generation"]
        self.client.post("/jobs", json={
            "type": random.choice(job_types),
            "payload": {"test_data": "performance_test"},
            "priority": random.randint(0, 1)
        })

    @task(3)
    def view_jobs(self):
        self.client.get("/jobs")

    @task(2)
    def view_stats(self):
        self.client.get("/stats")
