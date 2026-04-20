from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def _create_posted_transaction(client: TestClient, amount_minor: int = 100000) -> int:
    draft = client.post("/transactions/draft", json={"merchant": "Test Txn"}).json()
    transaction_id = draft["id"]
    post_response = client.post(
        f"/transactions/{transaction_id}/post",
        json={
            "amount_minor": amount_minor,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": datetime.now().isoformat(),
        },
    )
    assert post_response.status_code == 200
    return transaction_id


def test_transaction_scoped_claim_requires_reimburser() -> None:
    client = TestClient(app)
    transaction_id = _create_posted_transaction(client)

    invalid_response = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": transaction_id,
            "reimburser_id": "",
            "amount_expected_minor": 50000,
        },
    )

    assert invalid_response.status_code == 422

    valid_response = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": transaction_id,
            "reimburser_id": "rahul",
            "amount_expected_minor": 50000,
        },
    )

    assert valid_response.status_code == 201
    body = valid_response.json()
    assert body["status"] == "pending"
    assert body["amount_received_minor"] == 0
    assert body["amount_pending_minor"] == 50000


def test_fifo_allocation_is_scoped_per_reimburser() -> None:
    client = TestClient(app)
    tx1 = _create_posted_transaction(client)
    tx2 = _create_posted_transaction(client)
    tx3 = _create_posted_transaction(client)

    claim_one = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": tx1,
            "reimburser_id": "rahul",
            "amount_expected_minor": 100000,
        },
    )
    assert claim_one.status_code == 201

    claim_two = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": tx2,
            "reimburser_id": "rahul",
            "amount_expected_minor": 50000,
        },
    )
    assert claim_two.status_code == 201

    claim_other_reimburser = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": tx3,
            "reimburser_id": "aman",
            "amount_expected_minor": 70000,
        },
    )
    assert claim_other_reimburser.status_code == 201

    receipt_response = client.post(
        "/reimbursements/receipts",
        json={"reimburser_id": "rahul", "amount_received_minor": 120000},
    )

    assert receipt_response.status_code == 200
    receipt_body = receipt_response.json()
    assert receipt_body["unapplied_credit_minor"] == 0
    assert len(receipt_body["allocations"]) == 2

    claims = client.get("/reimbursements/claims").json()
    by_id = {claim["id"]: claim for claim in claims}

    first_claim = by_id[claim_one.json()["id"]]
    second_claim = by_id[claim_two.json()["id"]]
    third_claim = by_id[claim_other_reimburser.json()["id"]]

    assert first_claim["status"] == "settled"
    assert first_claim["amount_received_minor"] == 100000
    assert second_claim["status"] == "partial"
    assert second_claim["amount_received_minor"] == 20000
    assert third_claim["status"] == "pending"
    assert third_claim["amount_received_minor"] == 0


def test_over_receipt_becomes_credit_and_auto_applies_to_future_claim() -> None:
    client = TestClient(app)
    tx1 = _create_posted_transaction(client)
    tx2 = _create_posted_transaction(client)

    first_claim = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": tx1,
            "reimburser_id": "rahul",
            "amount_expected_minor": 60000,
        },
    )
    assert first_claim.status_code == 201

    receipt_response = client.post(
        "/reimbursements/receipts",
        json={"reimburser_id": "rahul", "amount_received_minor": 100000},
    )
    assert receipt_response.status_code == 200
    assert receipt_response.json()["unapplied_credit_minor"] == 40000

    second_claim = client.post(
        "/reimbursements/claims",
        json={
            "transaction_id": tx2,
            "reimburser_id": "rahul",
            "amount_expected_minor": 70000,
        },
    )
    assert second_claim.status_code == 201

    second_claim_body = second_claim.json()
    assert second_claim_body["status"] == "partial"
    assert second_claim_body["amount_received_minor"] == 40000
    assert second_claim_body["amount_pending_minor"] == 30000

    credit_lookup = client.get("/reimbursements/credits/rahul")
    assert credit_lookup.status_code == 200
    assert credit_lookup.json()["unapplied_credit_minor"] == 0
