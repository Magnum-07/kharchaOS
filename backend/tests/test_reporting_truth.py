from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_draft(client: TestClient, amount_minor: int, event_time: str) -> int:
    response = client.post(
        "/transactions/draft",
        json={
            "amount_minor": amount_minor,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": event_time,
            "merchant": "Draft",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def _create_posted(client: TestClient, amount_minor: int, event_time: str) -> int:
    draft_id = _create_draft(client, amount_minor, event_time)
    post_response = client.post(f"/transactions/{draft_id}/post", json={})
    assert post_response.status_code == 200
    return draft_id


def _dashboard(client: TestClient, month: str) -> dict:
    response = client.get(f"/reports/dashboard?month={month}")
    assert response.status_code == 200
    return response.json()


def test_dashboard_uses_latest_restated_truth() -> None:
    client = TestClient(app)
    transaction_id = _create_posted(client, 10000, "2026-01-10T09:00:00+05:30")

    before = _dashboard(client, "2026-01")
    assert before["paid_amount_minor"] == 10000

    edit_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"amount_minor": 12000, "correction_reason": "restated amount"},
    )
    assert edit_response.status_code == 200

    after = _dashboard(client, "2026-01")
    assert after["paid_amount_minor"] == 12000
    assert after["intrinsic_expense_minor"] == 12000


def test_dashboard_excludes_drafts_from_metrics() -> None:
    client = TestClient(app)
    _create_draft(client, 7000, "2026-01-12T10:00:00+05:30")
    _create_posted(client, 5000, "2026-01-13T10:00:00+05:30")

    report = _dashboard(client, "2026-01")
    assert report["paid_amount_minor"] == 5000
    assert report["intrinsic_expense_minor"] == 5000


def test_expected_vs_realized_net_metrics() -> None:
    client = TestClient(app)
    transaction_id = _create_posted(client, 100000, datetime.now().isoformat())

    claim_response = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": transaction_id,
            "reimburser_id": "company",
            "amount_expected_minor": 80000,
        },
    )
    assert claim_response.status_code == 201

    receipt_response = client.post(
        "/reimbursements/receipts",
        json={"reimburser_id": "company", "amount_received_minor": 50000},
    )
    assert receipt_response.status_code == 200

    month = datetime.now().strftime("%Y-%m")
    report = _dashboard(client, month)
    assert report["effective_burden_minor"] == 100000
    assert report["expected_reimbursement_minor"] == 80000
    assert report["received_reimbursement_minor"] == 50000
    assert report["expected_net_expense_minor"] == 20000
    assert report["realized_net_expense_minor"] == 50000
