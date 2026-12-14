from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app import services
from app.main import create_app

EIGHT, UNLIMITED = 2, 3


@pytest.fixture
def api(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    with TestClient(app) as client:
        yield client


def register(api, phone="+79990000000"):
    response = api.post("/clients", json={"name": "Иван", "phone": phone})
    assert response.status_code == 201
    return response.json()["id"]


def buy(api, client_id, plan_id):
    return api.post(f"/clients/{client_id}/memberships", json={"plan_id": plan_id})


def visit(api, client_id):
    return api.post(f"/clients/{client_id}/visits")


def test_duplicate_phone_returns_409(api):
    register(api)
    response = api.post("/clients", json={"name": "Пётр", "phone": "+79990000000"})
    assert response.status_code == 409


def test_visits_are_spent_and_then_rejected(api):
    client_id = register(api)
    assert buy(api, client_id, EIGHT).status_code == 201

    for expected_left in range(7, -1, -1):
        response = visit(api, client_id)
        assert response.status_code == 201
        assert response.json()["visits_left"] == expected_left

    response = visit(api, client_id)
    assert response.status_code == 400
    assert response.json()["detail"] == "Нет активного абонемента"


def test_unlimited_visits_are_not_spent(api):
    client_id = register(api)
    buy(api, client_id, UNLIMITED)

    for _ in range(10):
        response = visit(api, client_id)
        assert response.status_code == 201
        assert response.json()["visits_left"] is None

    assert len(api.get(f"/clients/{client_id}/visits").json()) == 10


def test_second_active_membership_returns_409(api):
    client_id = register(api)
    buy(api, client_id, EIGHT)
    assert buy(api, client_id, UNLIMITED).status_code == 409


def test_membership_expires(api, monkeypatch):
    client_id = register(api)
    end_date = date.fromisoformat(buy(api, client_id, UNLIMITED).json()["end_date"])

    monkeypatch.setattr(services, "today", lambda: end_date)
    assert visit(api, client_id).status_code == 201

    monkeypatch.setattr(services, "today", lambda: end_date + timedelta(days=1))
    assert visit(api, client_id).status_code == 400
    assert api.get(f"/clients/{client_id}").json()["active_membership"] is None


def test_history_is_newest_first(api):
    client_id = register(api)
    buy(api, client_id, EIGHT)
    first = visit(api, client_id).json()["id"]
    second = visit(api, client_id).json()["id"]

    history = api.get(f"/clients/{client_id}/visits").json()
    assert [item["id"] for item in history] == [second, first]