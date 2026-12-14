"""API contract tests for TruthScan (model inference is mocked)."""

import io

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        main,
        "predict_image",
        lambda image: ("REAL", 98.0, 0.98),
    )
    return TestClient(main.app)


def _png_bytes():
    image = np.zeros((16, 16, 3), dtype=np.uint8)
    ok, encoded = cv2.imencode(".png", image)
    assert ok
    return encoded.tobytes()


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_returns_stable_response_contract(client):
    response = client.post(
        "/predict",
        files={"file": ("sample.png", io.BytesIO(_png_bytes()), "image/png")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == "REAL"
    assert body["confidence"] == 98.0
    assert body["raw_score"] == 0.98
    assert body["real_probability"] == 98.0
    assert body["fake_probability"] == 2.0


def test_predict_rejects_invalid_image(client):
    response = client.post(
        "/predict",
        files={"file": ("not-image.png", io.BytesIO(b"not an image"), "image/png")},
    )
    assert response.status_code == 415


def test_predict_rejects_empty_upload(client):
    response = client.post(
        "/predict",
        files={"file": ("empty.png", io.BytesIO(b""), "image/png")},
    )
    assert response.status_code == 400


def test_predict_enforces_upload_limit(client, monkeypatch):
    monkeypatch.setattr(main, "MAX_UPLOAD_BYTES", 8)
    response = client.post(
        "/predict",
        files={"file": ("large.png", io.BytesIO(b"x" * 20), "image/png")},
    )
    assert response.status_code == 413
