
from fastapi.testclient import TestClient

from src.repository_doctor.api.main import app

client = TestClient(app)


def test_health_check():

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "AI Repository Doctor"
