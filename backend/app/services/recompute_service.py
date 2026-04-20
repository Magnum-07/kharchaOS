from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Tuple

from sqlalchemy.orm import Session

from app.models.reporting_period import ReportingPeriod
from app.models.transaction import Transaction, TransactionState
from app.models.transaction_component import ComponentKind, TransactionComponent
from app.services.reimbursement_service import create_adjustment_claim_for_transaction


SEMANTIC_FIELDS = {
    "amount_minor",
    "account_id",
    "category",
    "event_time",
    "merchant",
    "notes",
    "state",
}


def transaction_snapshot(transaction: Transaction) -> Dict[str, Any]:
    return {
        "id": transaction.id,
        "amount_minor": transaction.amount_minor,
        "account_id": transaction.account_id,
        "category": transaction.category,
        "event_time": transaction.event_time,
        "merchant": transaction.merchant,
        "notes": transaction.notes,
        "state": transaction.state.value,
    }


def semantic_change(before_state: Dict[str, Any], after_state: Dict[str, Any]) -> bool:
    for field in SEMANTIC_FIELDS:
        if before_state.get(field) != after_state.get(field):
            return True
    return False


def get_personal_amount_for_transaction(db: Session, transaction: Transaction) -> int:
    if transaction.state == TransactionState.POSTED_PENDING_ALLOCATION:
        return transaction.amount_minor or 0

    if transaction.state != TransactionState.POSTED_ALLOCATED:
        return 0

    personal_total = (
        db.query(TransactionComponent)
        .filter(
            TransactionComponent.transaction_id == transaction.id,
            TransactionComponent.kind == ComponentKind.PERSONAL,
        )
        .with_entities(TransactionComponent.amount_minor)
        .all()
    )
    return sum(value for (value,) in personal_total)


def _month_bounds_utc(month: str) -> Tuple[datetime, datetime]:
    year_str, month_str = month.split("-")
    year = int(year_str)
    month_value = int(month_str)

    start = datetime(year, month_value, 1, tzinfo=timezone.utc)
    if month_value == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month_value + 1, 1, tzinfo=timezone.utc)
    return start, end


def month_total_personal_minor(db: Session, month: str) -> int:
    start, end = _month_bounds_utc(month)
    transactions = (
        db.query(Transaction)
        .filter(
            Transaction.event_time >= start,
            Transaction.event_time < end,
            Transaction.state.in_(
                [TransactionState.POSTED_PENDING_ALLOCATION, TransactionState.POSTED_ALLOCATED]
            ),
        )
        .order_by(Transaction.id.asc())
        .all()
    )

    return sum(get_personal_amount_for_transaction(db, transaction) for transaction in transactions)


def close_reporting_period(db: Session, month: str) -> ReportingPeriod:
    period = db.query(ReportingPeriod).filter(ReportingPeriod.month == month).one_or_none()
    if period is None:
        period = ReportingPeriod(month=month, closed=True, closed_at=datetime.now(timezone.utc))
    else:
        period.closed = True
        period.closed_at = datetime.now(timezone.utc)
    db.add(period)
    db.commit()
    db.refresh(period)
    return period


def is_period_closed(db: Session, month: str) -> bool:
    period = db.query(ReportingPeriod).filter(ReportingPeriod.month == month).one_or_none()
    return bool(period and period.closed)


def recompute_after_transaction_edit(
    db: Session,
    *,
    transaction: Transaction,
    before_state: Dict[str, Any],
    after_state: Dict[str, Any],
) -> None:
    if before_state.get("amount_minor") != after_state.get("amount_minor"):
        create_adjustment_claim_for_transaction(db, transaction.id)
