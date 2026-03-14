from common.worker import celery_app
import common.tasks # Ensure tasks are registered

if __name__ == "__main__":
    celery_app.start()
