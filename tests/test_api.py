
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()

    assert data


def test_ask_endpoint():
    response = client.post(
        "/ask",
        json={
            "q": "Which monitoring station recorded the highest average PM2.5?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "answer" in data
    assert "sources" in data
    assert "confidence" in data

    assert "Punjabi Bagh" in data["answer"]
    assert len(data["sources"]) > 0
    assert 0 <= data["confidence"] <= 1


def test_ask_endpoint_with_empty_question():
    response = client.post(
        "/ask",
        json={"q": ""}
    )

    assert response.status_code == 422
