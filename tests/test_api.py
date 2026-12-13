import os
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import app as backend_app

client = TestClient(backend_app.app)


def fake_classifier(text: str, **kwargs: object) -> list[dict[str, float | str]]:
    return [
        {"label": "NEGATIVE", "score": 0.1},
        {"label": "POSITIVE", "score": 0.9},
    ]


def test_health_is_public() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analysis_requires_api_key() -> None:
    with patch.dict(os.environ, {"API_KEY": "test-key"}):
        response = client.post("/analyze", json={"text": "Great product"})
    assert response.status_code == 401


def test_analysis_returns_sentiment_scores() -> None:
    with patch.dict(os.environ, {"API_KEY": "test-key"}):
        with patch.object(backend_app, "get_classifier", return_value=fake_classifier):
            response = client.post(
                "/analyze",
                headers={"X-API-Key": "test-key"},
                json={"text": "Great product"},
            )

    assert response.status_code == 200
    assert response.json() == {
        "sentiment": "positive",
        "confidence": 0.9,
        "positive_score": 0.9,
        "negative_score": 0.1,
    }


def test_analysis_rejects_blank_text() -> None:
    with patch.dict(os.environ, {"API_KEY": "test-key"}):
        response = client.post(
            "/analyze",
            headers={"X-API-Key": "test-key"},
            json={"text": "   "},
        )
    assert response.status_code == 422
