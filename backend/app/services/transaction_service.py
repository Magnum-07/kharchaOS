from sqlalchemy.orm import Session

from app.models.transaction import Transaction, TransactionState
from app.schemas.transaction import TransactionCreateDraft, TransactionPostPayload, TransactionUpdate
from app.services.recompute_service import (
    recompute_after_transaction_edit,
    semantic_change,
    transaction_snapshot,
)
from app.services.revision_service import log_revision

POST_REQUIRED_FIELDS = ("amount_minor", "account_id", "category", "event_time")


class TransactionValidationError(ValueError):
    pass


def create_draft(db: Session, payload: TransactionCreateDraft) -> Transaction:
    record = Transaction(**payload.model_dump(exclude_unset=True), state=TransactionState.DRAFT)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_transaction(db: Session, transaction: Transaction, payload: TransactionUpdate) -> Transaction:
    if transaction.state == TransactionState.VOIDED:
        raise TransactionValidationError("Voided transactions cannot be edited.")

    before_state = transaction_snapshot(transaction)
    updates = payload.model_dump(exclude_unset=True)
    reason = updates.pop("correction_reason", None)

    for key, value in updates.items():
        setattr(transaction, key, value)

    after_state = transaction_snapshot(transaction)

    if semantic_change(before_state, after_state):
        log_revision(
            db,
            entity_type="transaction",
            entity_id=transaction.id,
            before_state=before_state,
            after_state=after_state,
            reason=reason,
        )
        recompute_after_transaction_edit(
            db,
            transaction=transaction,
            before_state=before_state,
            after_state=after_state,
        )

    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def post_transaction(db: Session, transaction: Transaction, payload: TransactionPostPayload) -> Transaction:
    if transaction.state == TransactionState.VOIDED:
        raise TransactionValidationError("Voided transactions cannot be posted.")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(transaction, key, value)

    missing = [field for field in POST_REQUIRED_FIELDS if getattr(transaction, field) in (None, "")]
    if missing:
        raise TransactionValidationError(
            f"Missing required fields for posting: {', '.join(missing)}"
        )

    transaction.state = TransactionState.POSTED_PENDING_ALLOCATION
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def void_transaction(db: Session, transaction: Transaction) -> Transaction:
    transaction.state = TransactionState.VOIDED
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction
