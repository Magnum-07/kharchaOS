from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import SessionLocal, engine
from app.main import app
from app.models import Base
from app.models.transaction import Transaction
from app.services.allocation_service import get_personal_amount_minor


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_posted_pending_transaction(client: TestClient) -> int:
    draft = client.post("/transactions/draft", json={}).json()
    transaction_id = draft["id"]
    post_response = client.post(
        f"/transactions/{transaction_id}/post",
        json={
            "amount_minor": 300000,
            "account_id": "hdfc_cc_01",
            "category": "Groceries",
            "event_time": datetime.now().isoformat(),
            "merchant": "Blinkit",
        },
    )
    assert post_response.status_code == 200
    assert post_response.json()["state"] == "posted_pending_allocation"
    return transaction_id


def test_allocation_completion_transitions_to_posted_allocated() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_pending_transaction(client)

    response = client.post(
        f"/transactions/{transaction_id}/allocation",
        json={
            "components": [
                {"kind": "personal", "amount_minor": 120000},
                {"kind": "shared", "amount_minor": 100000},
                {"kind": "reimbursable", "amount_minor": 80000},
            ]
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["transaction"]["state"] == "posted_allocated"
    assert len(payload["components"]) == 3


def test_allocation_rejects_sum_mismatch() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_pending_transaction(client)

    response = client.post(
        f"/transactions/{transaction_id}/allocation",
        json={"components": [{"kind": "personal", "amount_minor": 120000}]},
    )

    assert response.status_code == 400
    assert "must equal transaction amount" in response.json()["detail"]


def test_pending_allocation_rule_counts_full_amount_as_personal() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_pending_transaction(client)

    with SessionLocal() as db:
        transaction = db.get(Transaction, transaction_id)
        assert transaction is not None
        assert get_personal_amount_minor(db, transaction) == 300000

    allocate_response = client.post(
        f"/transactions/{transaction_id}/allocation",
        json={
            "components": [
                {"kind": "personal", "amount_minor": 120000},
                {"kind": "shared", "amount_minor": 100000},
                {"kind": "reimbursable", "amount_minor": 80000},
            ]
        },
    )
    assert allocate_response.status_code == 200

    with SessionLocal() as db:
        transaction = db.get(Transaction, transaction_id)
        assert transaction is not None
        assert get_personal_amount_minor(db, transaction) == 120000
