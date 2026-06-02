import os

from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app

os.environ["MOCK_MODE"] = "true"

# Initialize database before tests
init_db()

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_generate_conspiracy():
    response = client.post(
        "/conspiracies/generate",
        json={"category": "satoshi"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "theory" in data
    assert "category" in data


def test_generate_invalid_category():
    response = client.post(
        "/conspiracies/generate",
        json={"category": "invalid"},
    )
    assert response.status_code == 400


def test_list_conspiracies():
    response = client.get("/conspiracies")
    assert response.status_code == 200


def test_predictions():
    response = client.get("/predictions/pending")
    assert response.status_code == 200


def test_evidence():
    # Generate a conspiracy first so there is data
    client.post("/conspiracies/generate", json={"category": "aliens"})
    # Get list to find an id
    resp = client.get("/conspiracies")
    conspiracies = resp.json()
    if conspiracies:
        cid = conspiracies[0]["id"]
        response = client.get(f"/conspiracies/{cid}/evidence")
        assert response.status_code == 200
