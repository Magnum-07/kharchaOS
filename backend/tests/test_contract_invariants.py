from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import Integer, inspect

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_posted_transaction(client: TestClient, amount_minor: int, event_time: str) -> int:
    draft_response = client.post(
        "/transactions/draft",
        json={
            "amount_minor": amount_minor,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": event_time,
            "merchant": "Invariant",
        },
    )
    assert draft_response.status_code == 201
    transaction_id = draft_response.json()["id"]

    post_response = client.post(f"/transactions/{transaction_id}/post", json={})
    assert post_response.status_code == 200
    return transaction_id


def test_money_columns_use_integer_storage() -> None:
    mapper = inspect(engine)

    integer_money_columns = {
        "transactions": ["amount_minor"],
        "transaction_components": ["amount_minor"],
        "shared_expenses": ["total_amount_minor", "collectible_minor", "intrinsic_expense_minor", "effective_burden_minor"],
        "shared_participants": ["share_minor", "contribution_minor", "pre_balance_minor", "event_cash_in_minor", "post_balance_minor"],
        "reimbursement_claims": ["amount_expected_minor", "amount_received_minor"],
        "receipt_allocations": ["amount_allocated_minor"],
        "unapplied_credits": ["amount_minor"],
    }

    for table_name, columns in integer_money_columns.items():
        table_columns = {column["name"]: column["type"] for column in mapper.get_columns(table_name)}
        for column_name in columns:
            assert column_name in table_columns
            assert isinstance(table_columns[column_name], Integer)


def test_state_machine_happy_path_and_void_transition() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client, 10000, "2026-01-15T09:00:00+05:30")

    posted = client.get("/transactions").json()[0]
    assert posted["id"] == transaction_id
    assert posted["state"] == "posted_pending_allocation"

    allocation_response = client.post(
        f"/transactions/{transaction_id}/allocation",
        json={"components": [{"kind": "personal", "amount_minor": 10000}]},
    )
    assert allocation_response.status_code == 200
    assert allocation_response.json()["transaction"]["state"] == "posted_allocated"

    void_response = client.post(f"/transactions/{transaction_id}/void")
    assert void_response.status_code == 200
    assert void_response.json()["state"] == "voided"


def test_drafts_never_impact_dashboard_totals() -> None:
    client = TestClient(app)

    draft_response = client.post(
        "/transactions/draft",
        json={
            "amount_minor": 9900,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": "2026-01-20T11:00:00+05:30",
        },
    )
    assert draft_response.status_code == 201

    _create_posted_transaction(client, 1100, "2026-01-20T11:00:00+05:30")

    report = client.get("/reports/dashboard?month=2026-01")
    assert report.status_code == 200
    assert report.json()["paid_amount_minor"] == 1100


def test_shared_sign_convention_positive_and_negative_balances() -> None:
    client = TestClient(app)

    seed = client.post(
        "/shared-expenses",
        json={
            "title": "Seed Debt",
            "total_amount_minor": 40000,
            "event_time": datetime.now().isoformat(),
            "participants": [
                {"name": "You", "is_you": True, "share_minor": 20000, "contribution_minor": 0},
                {"name": "Rahul", "is_you": False, "share_minor": 20000, "contribution_minor": 40000},
            ],
        },
    )
    assert seed.status_code == 201

    second = client.post(
        "/shared-expenses",
        json={
            "title": "Reconcile",
            "total_amount_minor": 100000,
            "event_time": datetime.now().isoformat(),
            "participants": [
                {"name": "You", "is_you": True, "share_minor": 20000, "contribution_minor": 100000},
                {"name": "Rahul", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
                {"name": "Aman", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
                {"name": "Neha", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
                {"name": "Sid", "is_you": False, "share_minor": 20000, "contribution_minor": 0},
            ],
        },
    )
    assert second.status_code == 201
    participants = second.json()["participants"]
    rahul = next(item for item in participants if item["name"] == "Rahul")
    aman = next(item for item in participants if item["name"] == "Aman")

    assert rahul["pre_balance_minor"] < 0
    assert rahul["post_balance_minor"] == 0
    assert aman["pre_balance_minor"] == 0
    assert aman["post_balance_minor"] > 0
