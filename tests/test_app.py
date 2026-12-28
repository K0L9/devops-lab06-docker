"""Testy jednostkowe: bez prawdziwej bazy (funkcje modułu `db` są podmieniane)."""
import pytest

from app import create_app, db


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("DB_HOST", raising=False)
    return create_app(testing=True).test_client()


def test_works_without_database(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["database"] == "not configured"
    assert client.get("/").status_code == 200


@pytest.mark.parametrize("connected, code", [(True, 200), (False, 503)])
def test_health_reports_database(client, monkeypatch, connected, code):
    monkeypatch.setenv("DB_HOST", "db")
    monkeypatch.setattr(db, "check_connection", lambda: connected)
    assert client.get("/health").status_code == code


@pytest.mark.parametrize("body", [{}, {"text": "  "}, ["x"]])
def test_note_requires_text(client, monkeypatch, body):
    monkeypatch.setenv("DB_HOST", "db")
    assert client.post("/api/notes", json=body).status_code == 400
