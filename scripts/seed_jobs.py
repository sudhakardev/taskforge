import requests
import random
import time
import concurrent.futures

API_URL = "http://localhost:8000/jobs"
JOB_TYPES = ["image_processing", "ai_inference", "data_processing", "report_generation"]

def submit_job(i):
    payload = {
        "type": random.choice(JOB_TYPES),
        "payload": {"task_id": i, "data": "dummy data"},
        "priority": random.randint(0, 1)
    }
    try:
        response = requests.post(API_URL, json=payload, timeout=5)
        if response.status_code == 201:
            return True
        return False
    except Exception as e:
        print(f"Error submitting job {i}: {e}")
        return False

def run_load_test(count=1000):
    print(f"Starting load test with {count} jobs...")
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(submit_job, range(count)))
    
    end_time = time.time()
    success_count = sum(results)
    print(f"Load test complete!")
    print(f"Total jobs: {count}")
    print(f"Successful submissions: {success_count}")
    print(f"Failed submissions: {count - success_count}")
    print(f"Total time: {end_time - start_time:.2f} seconds")
    print(f"Throughput: {success_count / (end_time - start_time):.2f} jobs/sec")

if __name__ == "__main__":
    # Submit 100 jobs initially for demo
    run_load_test(100)
