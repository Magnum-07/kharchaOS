from datetime import datetime

from fastapi.testclient import TestClient

from app.db.session import engine
from app.main import app
from app.models import Base


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_create_draft_defaults_to_draft_state() -> None:
    client = TestClient(app)

    response = client.post(
        "/transactions/draft",
        json={"merchant": "Blinkit", "notes": "Quick capture"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["state"] == "draft"
    assert data["merchant"] == "Blinkit"


def test_post_requires_core_fields() -> None:
    client = TestClient(app)

    draft_response = client.post("/transactions/draft", json={"merchant": "Cafe"})
    draft_id = draft_response.json()["id"]

    post_response = client.post(f"/transactions/{draft_id}/post", json={})

    assert post_response.status_code == 400
    assert "Missing required fields" in post_response.json()["detail"]


def test_post_transitions_to_posted_pending_allocation() -> None:
    client = TestClient(app)

    draft_response = client.post("/transactions/draft", json={})
    draft_id = draft_response.json()["id"]

    post_response = client.post(
        f"/transactions/{draft_id}/post",
        json={
            "amount_minor": 32000,
            "account_id": "hdfc_cc_01",
            "category": "Food",
            "event_time": datetime.now().isoformat(),
            "merchant": "Foo Bar",
        },
    )

    assert post_response.status_code == 200
    assert post_response.json()["state"] == "posted_pending_allocation"


def test_void_transition_sets_voided_state() -> None:
    client = TestClient(app)

    draft_response = client.post("/transactions/draft", json={"merchant": "Uber"})
    draft_id = draft_response.json()["id"]

    void_response = client.post(f"/transactions/{draft_id}/void")

    assert void_response.status_code == 200
    assert void_response.json()["state"] == "voided"
