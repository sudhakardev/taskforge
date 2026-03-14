# Taskforge: Distributed Job Queue & AI Task Processing Platform

Taskforge is a production-grade, distributed asynchronous task processing system built with Python, FastAPI, Redis, Celery, and PostgreSQL. It demonstrates modern backend architecture patterns for handling high-volume background workloads such as image processing, AI inference, and data analysis.

## 🚀 Key Features

- **Distributed Architecture**: Decoupled API and Worker services for independent scaling.
- **Real-Time Updates**: **[NEW]** WebSocket integrated dashboard for instant job notifications.
- **Priority Routing**: **[NEW]** Dedicated high-priority queues for critical tasks.
- **Admin Operations**: **[NEW]** Central console to flush queues and retry failed jobs.
- **Structured Logging**: **[NEW]** JSON-formatted logs for better observability and analytics.
- **Intelligent Retries**: Baked-in exponential backoff for failed tasks.
- **Dockerized Environment**: One-command setup for the entire infrastructure.

## 🏗 System Architecture

```mermaid
graph TD
    Client[Client / Load Tester] -->|HTTP POST /jobs| API[FastAPI API Service]
    API -->|Submit Task| Redis{Redis Message Broker}
    API -->|Store Metadata| Postgres[(PostgreSQL DB)]
    
    Redis -->|Consume Task| Worker1[Celery Worker 1]
    Redis -->|Consume Task| Worker2[Celery Worker 2]
    Redis -->|Consume Task| WorkerN[Celery Worker N]
    
    Worker1 -->|Update Status| Postgres
    Worker2 -->|Update Status| Postgres
    WorkerN -->|Update Status| Postgres
    
    Dashboard[Monitoring Dashboard] -->|Query Stats| Postgres
    Flower[Celery Flower] -->|Monitor Workers| Redis
```

## 🛠 Tech Stack

- **Framework**: `FastAPI` (High-performance Python API)
- **Task Queue**: `Celery` + `Redis` (Broker/Backend)
- **Database**: `PostgreSQL` (Job Persistence)
- **Monitoring**: `Flower` (Worker observability) + Custom Dashboard
- **Load Testing**: `Locust` / Custom stress scripts
- **Containerization**: `Docker` & `Docker Compose`

## 🏁 Getting Started

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)

### One-Command Setup

Run the entire system using Docker Compose:

```bash
docker-compose up --build
```

The system will be available at:
- **API Service**: [http://localhost:8000](http://localhost:8000)
- **Dashboard**: [http://localhost:8001](http://localhost:8001)
- **Worker Monitoring (Flower)**: [http://localhost:5555](http://localhost:5555)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 📊 Monitoring & Performance

### Submitting Jobs via CLI
You can use the provided seed script to submit jobs to the system:

```bash
python scripts/seed_jobs.py
```

### Load Testing
The system is designed to handle thousands of concurrent jobs. Use the performance monitoring dashboard to see real-time throughput and worker activity.

## 📂 Project Structure

```text
taskforge/
├── api_service/      # FastAPI application (WebSockets + CORS + Admin)
├── worker_service/   # Celery worker entry point
├── dashboard/        # Real-time UI (WS Listener + Admin UI)
├── common/           # Shared models, JSON logger, and task definitions
├── tests/            # Integration tests
├── architecture-diagram.png
└── docker-compose.yml
```

## 🧠 Advanced Modules Implemented

### 1. Real-Time WebSockets
The dashboard now establishes a WebSocket connection to `ws://localhost:8000/ws`. Workers publish events to a Redis Pub/Sub channel, which the API broadcasts to all connected clients.

### 2. Multi-Queue Priority Routing
Tasks can be submitted with `priority: 1` to bypass standard queues.
```bash
# Submit high priority task
curl -X POST http://localhost:8000/jobs -d '{"type":"ai_inference", "priority": 1}'
```

### 3. Admin Console
Available directly on the dashboard, allowing you to:
- **Retry All Failed**: Mass-restart failed jobs with one click.
- **Flush Queue**: Purge the Redis message broker.

## ⚖ Scaling Strategy

1. **API Service**: Stateless and can be scaled horizontally behind a load balancer (e.g., Nginx).
2. **Workers**: Simply increase the replica count in Docker Compose to handle higher throughput.
   ```bash
   docker-compose up --scale worker=5
   ```
3. **Database**: Implement read replicas for the Dashboard to offload status queries from the primary DB.
4. **Queue**: Redis can be scaled using Redis Cluster for high availability.

## 🛡 Fault Tolerance

- **Retries**: Configured with a `max_retries=3` policy and exponential backoff.
- **Visibility Timeout**: Ensures tasks are returned to the queue if a worker crashes.
- **Database Persistence**: Job metadata is never lost, even if Redis is restarted.

---
Created by Antigravity AI for Portfolio Excellence.
