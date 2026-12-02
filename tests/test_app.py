"""Tests for the Reliable HTTP Service endpoints."""

import pytest

from app.main import app


@pytest.fixture
def client():
    """Provide a Flask test client without starting a server."""
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_returns_200(client):
    response = client.get("/")

    assert response.status_code == 200


def test_index_returns_expected_message_and_status(client):
    response = client.get("/")

    assert response.get_json() == {
        "message": "Reliable HTTP Service",
        "status": "running",
    }


def test_health_returns_200(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_health_returns_healthy_status(client):
    response = client.get("/health")

    assert response.get_json() == {"status": "healthy"}
