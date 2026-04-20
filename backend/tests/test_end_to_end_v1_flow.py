from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_v1_end_to_end_flow() -> None:
    client = TestClient(app)

    draft_response = client.post(
        "/transactions/draft",
        json={
            "amount_minor": 100000,
            "account_id": "hdfc_cc_01",
            "category": "Groceries",
            "event_time": datetime.now().isoformat(),
            "merchant": "Blinkit",
            "notes": "initial",
        },
    )
    assert draft_response.status_code == 201
    transaction_id = draft_response.json()["id"]

    post_response = client.post(f"/transactions/{transaction_id}/post", json={})
    assert post_response.status_code == 200
    assert post_response.json()["state"] == "posted_pending_allocation"

    allocation_response = client.post(
        f"/transactions/{transaction_id}/allocation",
        json={
            "components": [
                {"kind": "personal", "amount_minor": 30000},
                {"kind": "reimbursable", "amount_minor": 70000},
            ]
        },
    )
    assert allocation_response.status_code == 200
    assert allocation_response.json()["transaction"]["state"] == "posted_allocated"

    claim_response = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": transaction_id,
            "reimburser_id": "company",
            "amount_expected_minor": 70000,
        },
    )
    assert claim_response.status_code == 201
    claim_id = claim_response.json()["id"]

    receipt_response = client.post(
        "/reimbursements/receipts",
        json={"reimburser_id": "company", "amount_received_minor": 50000},
    )
    assert receipt_response.status_code == 200

    claims_after_receipt = client.get("/reimbursements/claims")
    assert claims_after_receipt.status_code == 200
    claim = next(item for item in claims_after_receipt.json() if item["id"] == claim_id)
    assert claim["status"] == "partial"
    assert claim["amount_pending_minor"] == 20000

    edit_response = client.patch(
        f"/transactions/{transaction_id}",
        json={"amount_minor": 120000, "correction_reason": "final invoice correction"},
    )
    assert edit_response.status_code == 200

    month = datetime.now().strftime("%Y-%m")
    dashboard = client.get(f"/reports/dashboard?month={month}")
    assert dashboard.status_code == 200
    payload = dashboard.json()
    assert payload["paid_amount_minor"] == 120000
    assert payload["expected_reimbursement_minor"] == 120000
    assert payload["received_reimbursement_minor"] == 50000

    revisions = client.get(f"/revisions?entity_type=transaction&entity_id={transaction_id}")
    assert revisions.status_code == 200
    assert len(revisions.json()) >= 1
