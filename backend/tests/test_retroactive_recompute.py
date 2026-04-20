from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_posted_transaction(client: TestClient, amount_minor: int, event_time: str) -> int:
    draft_response = client.post(
        "/transactions/draft",
        json={"merchant": "Test Merchant", "notes": "Seed"},
    )
    transaction_id = draft_response.json()["id"]

    post_response = client.post(
        f"/transactions/{transaction_id}/post",
        json={
            "amount_minor": amount_minor,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": event_time,
        },
    )
    assert post_response.status_code == 200
    return transaction_id


def _month_total(client: TestClient, month: str) -> int:
    response = client.get(f"/reports/monthly?month={month}")
    assert response.status_code == 200
    return response.json()["total_personal_amount_minor"]


def test_semantic_edit_writes_revision_log_entry() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client, 50000, "2026-01-10T12:00:00+05:30")

    update_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"amount_minor": 65000, "notes": "corrected value", "correction_reason": "wrong amount"},
    )
    assert update_response.status_code == 200

    revisions_response = client.get(
        f"/revisions?entity_type=transaction&entity_id={transaction_id}"
    )
    assert revisions_response.status_code == 200

    revisions = revisions_response.json()
    assert len(revisions) >= 1
    latest = revisions[0]
    assert latest["entity_type"] == "transaction"
    assert latest["entity_id"] == transaction_id
    assert latest["reason"] == "wrong amount"
    assert latest["before"]["amount_minor"] == 50000
    assert latest["after"]["amount_minor"] == 65000


def test_retroactive_restatement_uses_event_time() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client, 10000, "2026-01-15T09:00:00+05:30")

    assert _month_total(client, "2026-01") == 10000
    assert _month_total(client, "2026-02") == 0

    edit_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"event_time": "2026-02-10T10:00:00+05:30", "correction_reason": "wrong date"},
    )
    assert edit_response.status_code == 200

    assert _month_total(client, "2026-01") == 0
    assert _month_total(client, "2026-02") == 10000


def test_closed_periods_still_restate_after_edit() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client, 8000, "2026-01-05T10:00:00+05:30")

    close_response = client.post("/reports/periods/close", json={"month": "2026-01"})
    assert close_response.status_code == 200
    assert close_response.json()["closed"] is True

    assert _month_total(client, "2026-01") == 8000

    edit_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"amount_minor": 12000, "correction_reason": "receipt fix"},
    )
    assert edit_response.status_code == 200

    assert _month_total(client, "2026-01") == 12000


def test_settled_claims_preserved_and_delta_adjustment_created() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client, 100000, datetime.now().isoformat())

    claim_response = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": transaction_id,
            "reimburser_id": "rahul",
            "amount_expected_minor": 100000,
        },
    )
    assert claim_response.status_code == 201
    claim_id = claim_response.json()["id"]

    receipt_response = client.post(
        "/reimbursements/receipts",
        json={"reimburser_id": "rahul", "amount_received_minor": 100000},
    )
    assert receipt_response.status_code == 200

    settled_claim = next(
        claim for claim in client.get("/reimbursements/claims").json() if claim["id"] == claim_id
    )
    assert settled_claim["status"] == "settled"

    edit_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"amount_minor": 120000, "correction_reason": "final invoice higher"},
    )
    assert edit_response.status_code == 200

    claims_after_edit = client.get("/reimbursements/claims").json()
    original_claim = next(claim for claim in claims_after_edit if claim["id"] == claim_id)
    assert original_claim["status"] == "settled"
    assert original_claim["amount_received_minor"] == 100000

    adjustment_claims = [
        claim
        for claim in claims_after_edit
        if claim["transaction_id"] == transaction_id and claim["id"] != claim_id
    ]
    assert len(adjustment_claims) == 1
    assert adjustment_claims[0]["amount_expected_minor"] == 20000
    assert adjustment_claims[0]["status"] == "pending"
