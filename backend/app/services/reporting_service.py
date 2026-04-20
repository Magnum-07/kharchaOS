from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.reimbursement_claim import ReimbursementClaim
from app.models.transaction import Transaction, TransactionState
from app.services.recompute_service import get_personal_amount_for_transaction


def _month_bounds_utc(month: str) -> tuple[datetime, datetime]:
    year_str, month_str = month.split("-")
    year = int(year_str)
    month_value = int(month_str)

    start = datetime(year, month_value, 1, tzinfo=timezone.utc)
    if month_value == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month_value + 1, 1, tzinfo=timezone.utc)
    return start, end


def _posted_transactions_for_month(db: Session, month: str) -> list[Transaction]:
    start, end = _month_bounds_utc(month)
    return (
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


def _reimbursements_for_transactions(
    db: Session,
    transaction_ids: list[int],
) -> tuple[int, int]:
    if not transaction_ids:
        return 0, 0

    claims = (
        db.query(ReimbursementClaim)
        .filter(ReimbursementClaim.transaction_id.in_(transaction_ids))
        .all()
    )
    expected_minor = sum(claim.amount_expected_minor for claim in claims)
    received_minor = sum(claim.amount_received_minor for claim in claims)
    return expected_minor, received_minor


def dashboard_metrics(db: Session, month: str) -> dict[str, int | str]:
    transactions = _posted_transactions_for_month(db, month)
    transaction_ids = [transaction.id for transaction in transactions]

    paid_amount_minor = sum(transaction.amount_minor or 0 for transaction in transactions)
    intrinsic_expense_minor = sum(
        get_personal_amount_for_transaction(db, transaction) for transaction in transactions
    )
    effective_burden_minor = intrinsic_expense_minor
    expected_reimbursement_minor, received_reimbursement_minor = _reimbursements_for_transactions(
        db,
        transaction_ids,
    )

    return {
        "month": month,
        "paid_amount_minor": paid_amount_minor,
        "intrinsic_expense_minor": intrinsic_expense_minor,
        "effective_burden_minor": effective_burden_minor,
        "expected_reimbursement_minor": expected_reimbursement_minor,
        "received_reimbursement_minor": received_reimbursement_minor,
        "expected_net_expense_minor": effective_burden_minor - expected_reimbursement_minor,
        "realized_net_expense_minor": effective_burden_minor - received_reimbursement_minor,
    }


def explain_transaction(db: Session, transaction_id: int) -> dict[str, int]:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None:
        raise ValueError("Transaction not found.")

    paid_amount_minor = transaction.amount_minor or 0
    intrinsic_expense_minor = get_personal_amount_for_transaction(db, transaction)
    effective_burden_minor = intrinsic_expense_minor

    claims = (
        db.query(ReimbursementClaim)
        .filter(ReimbursementClaim.transaction_id == transaction_id)
        .all()
    )
    expected_reimbursement_minor = sum(claim.amount_expected_minor for claim in claims)
    received_reimbursement_minor = sum(claim.amount_received_minor for claim in claims)

    return {
        "transaction_id": transaction_id,
        "paid_amount_minor": paid_amount_minor,
        "intrinsic_expense_minor": intrinsic_expense_minor,
        "effective_burden_minor": effective_burden_minor,
        "expected_reimbursement_minor": expected_reimbursement_minor,
        "received_reimbursement_minor": received_reimbursement_minor,
        "expected_net_expense_minor": effective_burden_minor - expected_reimbursement_minor,
        "realized_net_expense_minor": effective_burden_minor - received_reimbursement_minor,
    }
