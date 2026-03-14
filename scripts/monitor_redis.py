import redis
import os
import time
from dotenv import load_dotenv

load_dotenv()

def monitor_redis():
    r = redis.from_url(os.getenv('CELERY_BROKER_URL'))
    p = r.pubsub()
    p.subscribe('job_updates')
    print("--- Monitoring Redis Job Updates (Pub/Sub) for 10 seconds ---")
    start = time.time()
    while time.time() - start < 10:
        msg = p.get_message(ignore_subscribe_messages=True)
        if msg:
            print(f"EVENT: {msg['data'].decode()}")
        time.sleep(0.5)
    print("--- Monitoring complete ---")

if __name__ == "__main__":
    monitor_redis()
