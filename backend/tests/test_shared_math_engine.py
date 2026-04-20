from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_shared_event(client: TestClient, payload: dict) -> dict:
    response = client.post("/shared-expenses", json=payload)
    assert response.status_code == 201
    return response.json()


def _default_dinner_payload() -> dict:
    return {
        "title": "Dinner",
        "total_amount_minor": 100000,
        "event_time": datetime.now().isoformat(),
        "participants": [
            {"name": "You", "is_you": True, "share_minor": 20000, "contribution_minor": 100000},
            {"name": "Rahul", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
            {"name": "Aman", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
            {"name": "Neha", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
            {"name": "Sid", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
        ],
    }


def test_shared_math_no_prior_debt() -> None:
    client = TestClient(app)

    result = _create_shared_event(client, _default_dinner_payload())

    assert result["summary"]["intrinsic_expense_minor"] == 20000
    assert result["summary"]["effective_burden_minor"] == 20000
    assert result["summary"]["collectible_minor"] == 80000

    rahul = next(item for item in result["participants"] if item["name"] == "Rahul")
    assert rahul["pre_balance_minor"] == 0
    assert rahul["event_cash_in_minor"] == 20000
    assert rahul["post_balance_minor"] == 20000


def test_shared_math_full_prior_debt_offset() -> None:
    client = TestClient(app)

    _create_shared_event(
        client,
        {
            "title": "Old Settlement",
            "total_amount_minor": 40000,
            "event_time": datetime.now().isoformat(),
            "participants": [
                {"name": "You", "is_you": True, "share_minor": 20000, "contribution_minor": 0},
                {"name": "Rahul", "is_you": False, "share_minor": 20000, "contribution_minor": 40000},
            ],
        },
    )

    result = _create_shared_event(client, _default_dinner_payload())

    rahul = next(item for item in result["participants"] if item["name"] == "Rahul")
    assert rahul["pre_balance_minor"] == -20000
    assert rahul["event_cash_in_minor"] == 0
    assert rahul["post_balance_minor"] == 0

    assert result["summary"]["collectible_minor"] == 60000
    assert result["summary"]["effective_burden_minor"] == 40000
    assert result["summary"]["intrinsic_expense_minor"] == 20000


def test_shared_math_partial_prior_debt_offset() -> None:
    client = TestClient(app)

    _create_shared_event(
        client,
        {
            "title": "Small Debt",
            "total_amount_minor": 25000,
            "event_time": datetime.now().isoformat(),
            "participants": [
                {"name": "You", "is_you": True, "share_minor": 12500, "contribution_minor": 7500},
                {"name": "Rahul", "is_you": False, "share_minor": 12500, "contribution_minor": 17500},
            ],
        },
    )

    result = _create_shared_event(client, _default_dinner_payload())

    rahul = next(item for item in result["participants"] if item["name"] == "Rahul")
    assert rahul["pre_balance_minor"] == -5000
    assert rahul["event_cash_in_minor"] == 15000
    assert rahul["post_balance_minor"] == 15000

    assert result["summary"]["collectible_minor"] == 75000
    assert result["summary"]["effective_burden_minor"] == 25000


def test_shared_balance_override_requires_reason() -> None:
    client = TestClient(app)
    payload = _default_dinner_payload()
    payload["participants"][1]["pre_balance_override_minor"] = -20000

    response = client.post("/shared-expenses", json=payload)

    assert response.status_code == 400
    assert "override reason" in response.json()["detail"].lower()
