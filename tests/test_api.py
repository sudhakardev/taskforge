from fastapi.testclient import TestClient
from api_service.main import app
import pytest

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "api-service"}

def test_create_job():
    payload = {
        "type": "image_processing",
        "payload": {"image_url": "http://example.com/image.jpg"}
    }
    response = client.post("/jobs", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["type"] == "image_processing"
    assert data["status"] == "queued"

def test_list_jobs():
    response = client.get("/jobs")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_stats():
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "completed" in data
