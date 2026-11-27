import pytest
from werkzeug.security import generate_password_hash

from app import create_app


@pytest.fixture
def client():
    app = create_app(
        {
            "TESTING": True,
            "LAB_USERNAME": "demo-user",
            "LAB_PASSWORD_HASH": generate_password_hash("test-only-password"),
            "MAX_FAILED_ATTEMPTS": 3,
            "RATE_LIMIT_WINDOW_SECONDS": 60,
        }
    )
    return app.test_client()


def test_accepts_valid_credentials(client):
    response = client.post(
        "/login",
        json={"username": "demo-user", "password": "test-only-password"},
    )

    assert response.status_code == 200
    assert response.json == {"message": "Authentication successful"}


def test_rejects_invalid_credentials(client):
    response = client.post(
        "/login", json={"username": "demo-user", "password": "wrong"}
    )

    assert response.status_code == 401
    assert response.json == {"error": "Invalid credentials"}


@pytest.mark.parametrize("payload", [None, [], {"username": "demo-user"}])
def test_rejects_malformed_credentials(client, payload):
    response = client.post("/login", json=payload)

    assert response.status_code == 400


def test_limits_repeated_failed_attempts(client):
    payload = {"username": "demo-user", "password": "wrong"}

    for _ in range(3):
        response = client.post("/login", json=payload)
        assert response.status_code == 401

    response = client.post("/login", json=payload)
    assert response.status_code == 429
    assert response.json == {"error": "Too many failed attempts"}
