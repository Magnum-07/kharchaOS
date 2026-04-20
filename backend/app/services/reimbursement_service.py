from __future__ import annotations

from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.reimbursement_claim import ClaimStatus, ReimbursementClaim
from app.models.receipt_allocation import ReceiptAllocation
from app.models.transaction import Transaction
from app.models.unapplied_credit import UnappliedCredit
from app.schemas.reimbursement import ClaimCreatePayload, ReceiptCreatePayload


class ReimbursementValidationError(ValueError):
    pass


def create_adjustment_claim_for_transaction(db: Session, transaction_id: int) -> ReimbursementClaim | None:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None or transaction.amount_minor is None:
        return None

    claims = (
        db.query(ReimbursementClaim)
        .filter(ReimbursementClaim.transaction_id == transaction_id)
        .order_by(ReimbursementClaim.created_at.asc(), ReimbursementClaim.id.asc())
        .all()
    )
    if not claims:
        return None

    reimburser_id = claims[0].reimburser_id
    current_expected = sum(claim.amount_expected_minor for claim in claims)
    delta_minor = transaction.amount_minor - current_expected

    if delta_minor == 0:
        return None

    if delta_minor < 0:
        credit = _get_or_create_credit(db, reimburser_id)
        credit.amount_minor += abs(delta_minor)
        db.add(credit)
        db.flush()
        return None

    adjustment_claim = ReimbursementClaim(
        transaction_id=transaction_id,
        reimburser_id=reimburser_id,
        amount_expected_minor=delta_minor,
        amount_received_minor=0,
        status=ClaimStatus.PENDING,
        due_date=None,
    )
    db.add(adjustment_claim)
    db.flush()
    return adjustment_claim


def _get_or_create_credit(db: Session, reimburser_id: str) -> UnappliedCredit:
    credit = (
        db.query(UnappliedCredit)
        .filter(UnappliedCredit.reimburser_id == reimburser_id)
        .one_or_none()
    )
    if credit is None:
        credit = UnappliedCredit(reimburser_id=reimburser_id, amount_minor=0)
        db.add(credit)
        db.flush()
    return credit


def _set_claim_status(claim: ReimbursementClaim) -> None:
    if claim.amount_received_minor <= 0:
        claim.status = ClaimStatus.PENDING
    elif claim.amount_received_minor >= claim.amount_expected_minor:
        claim.status = ClaimStatus.SETTLED
    else:
        claim.status = ClaimStatus.PARTIAL


def create_claim(db: Session, payload: ClaimCreatePayload) -> ReimbursementClaim:
    transaction = db.get(Transaction, payload.transaction_id)
    if transaction is None:
        raise ReimbursementValidationError("Transaction not found.")

    claim = ReimbursementClaim(
        transaction_id=payload.transaction_id,
        reimburser_id=payload.reimburser_id,
        amount_expected_minor=payload.amount_expected_minor,
        amount_received_minor=0,
        status=ClaimStatus.PENDING,
        due_date=payload.due_date,
    )
    db.add(claim)
    db.flush()

    credit = _get_or_create_credit(db, payload.reimburser_id)
    if credit.amount_minor > 0:
        auto_allocation_minor = min(credit.amount_minor, claim.amount_expected_minor)
        if auto_allocation_minor > 0:
            claim.amount_received_minor += auto_allocation_minor
            _set_claim_status(claim)
            credit.amount_minor -= auto_allocation_minor
            db.add(
                ReceiptAllocation(
                    claim_id=claim.id,
                    reimburser_id=payload.reimburser_id,
                    amount_allocated_minor=auto_allocation_minor,
                    receipt_reference=f"credit-auto-{uuid4().hex[:16]}",
                )
            )

    db.add(claim)
    db.add(credit)
    db.commit()
    db.refresh(claim)
    return claim


def list_claims(db: Session) -> list[ReimbursementClaim]:
    return db.query(ReimbursementClaim).order_by(ReimbursementClaim.id.asc()).all()


def record_receipt(
    db: Session,
    payload: ReceiptCreatePayload,
) -> tuple[list[ReceiptAllocation], int]:
    remaining_minor = payload.amount_received_minor
    receipt_reference = f"receipt-{uuid4().hex[:16]}"

    open_claims = (
        db.query(ReimbursementClaim)
        .filter(
            ReimbursementClaim.reimburser_id == payload.reimburser_id,
            ReimbursementClaim.status.in_([ClaimStatus.PENDING, ClaimStatus.PARTIAL]),
        )
        .order_by(ReimbursementClaim.created_at.asc(), ReimbursementClaim.id.asc())
        .all()
    )

    allocations: list[ReceiptAllocation] = []

    for claim in open_claims:
        if remaining_minor <= 0:
            break

        pending_minor = claim.amount_expected_minor - claim.amount_received_minor
        if pending_minor <= 0:
            continue

        allocation_minor = min(remaining_minor, pending_minor)
        claim.amount_received_minor += allocation_minor
        _set_claim_status(claim)
        remaining_minor -= allocation_minor

        allocation = ReceiptAllocation(
            claim_id=claim.id,
            reimburser_id=payload.reimburser_id,
            amount_allocated_minor=allocation_minor,
            receipt_reference=receipt_reference,
        )
        db.add(allocation)
        allocations.append(allocation)

    credit = _get_or_create_credit(db, payload.reimburser_id)
    if remaining_minor > 0:
        credit.amount_minor += remaining_minor

    db.add(credit)
    db.commit()

    persisted_allocations = (
        db.query(ReceiptAllocation)
        .filter(ReceiptAllocation.receipt_reference == receipt_reference)
        .order_by(ReceiptAllocation.id.asc())
        .all()
    )

    return persisted_allocations, credit.amount_minor


def get_credit_minor(db: Session, reimburser_id: str) -> int:
    credit = (
        db.query(UnappliedCredit)
        .filter(UnappliedCredit.reimburser_id == reimburser_id)
        .one_or_none()
    )
    if credit is None:
        return 0
    return credit.amount_minor
