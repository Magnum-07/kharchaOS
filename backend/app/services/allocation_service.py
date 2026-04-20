from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.transaction import Transaction, TransactionState
from app.models.transaction_component import ComponentKind, TransactionComponent
from app.schemas.allocation import AllocationPayload
from app.services.recompute_service import transaction_snapshot
from app.services.revision_service import log_revision


class AllocationValidationError(ValueError):
    pass


def save_allocation(
    db: Session,
    transaction: Transaction,
    payload: AllocationPayload,
) -> tuple[Transaction, list[TransactionComponent]]:
    if transaction.state == TransactionState.VOIDED:
        raise AllocationValidationError("Voided transactions cannot be allocated.")

    if transaction.state == TransactionState.DRAFT:
        raise AllocationValidationError("Draft transactions must be posted before allocation.")

    if transaction.amount_minor is None:
        raise AllocationValidationError("Transaction amount is required before allocation.")

    total_component_amount = sum(component.amount_minor for component in payload.components)
    if total_component_amount != transaction.amount_minor:
        raise AllocationValidationError(
            "Component total must equal transaction amount."
        )

    before_state = transaction_snapshot(transaction)
    before_components = (
        db.query(TransactionComponent)
        .filter(TransactionComponent.transaction_id == transaction.id)
        .order_by(TransactionComponent.id.asc())
        .all()
    )

    db.query(TransactionComponent).filter(
        TransactionComponent.transaction_id == transaction.id
    ).delete(synchronize_session=False)

    components: list[TransactionComponent] = []
    for component in payload.components:
        record = TransactionComponent(
            transaction_id=transaction.id,
            kind=component.kind,
            amount_minor=component.amount_minor,
        )
        db.add(record)
        components.append(record)

    transaction.state = TransactionState.POSTED_ALLOCATED
    db.add(transaction)
    after_state = transaction_snapshot(transaction)

    log_revision(
        db,
        entity_type="transaction",
        entity_id=transaction.id,
        before_state={
            **before_state,
            "components": [
                {
                    "kind": item.kind.value,
                    "amount_minor": item.amount_minor,
                }
                for item in before_components
            ],
        },
        after_state={
            **after_state,
            "components": [
                {
                    "kind": item.kind.value,
                    "amount_minor": item.amount_minor,
                }
                for item in components
            ],
        },
        reason="allocation update",
    )

    db.commit()
    db.refresh(transaction)

    saved_components = (
        db.query(TransactionComponent)
        .filter(TransactionComponent.transaction_id == transaction.id)
        .order_by(TransactionComponent.id.asc())
        .all()
    )
    return transaction, saved_components


def get_personal_amount_minor(db: Session, transaction: Transaction) -> int:
    if transaction.state == TransactionState.POSTED_PENDING_ALLOCATION:
        return transaction.amount_minor or 0

    if transaction.state != TransactionState.POSTED_ALLOCATED:
        return 0

    components = (
        db.query(TransactionComponent)
        .filter(TransactionComponent.transaction_id == transaction.id)
        .all()
    )
    return sum(
        component.amount_minor
        for component in components
        if component.kind == ComponentKind.PERSONAL
    )
