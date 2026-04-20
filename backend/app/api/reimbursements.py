from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.reimbursement_claim import ReimbursementClaim
from app.schemas.reimbursement import (
    ClaimCreatePayload,
    ClaimOut,
    CreditOut,
    ReceiptAllocationOut,
    ReceiptCreatePayload,
    ReceiptResultOut,
)
from app.services.reimbursement_service import (
    ReimbursementValidationError,
    create_claim,
    get_credit_minor,
    list_claims,
    record_receipt,
)

router = APIRouter(prefix="/reimbursements", tags=["reimbursements"])


def _claim_to_out(claim: ReimbursementClaim) -> ClaimOut:
    pending_minor = max(0, claim.amount_expected_minor - claim.amount_received_minor)
    return ClaimOut(
        id=claim.id,
        transaction_id=claim.transaction_id,
        reimburser_id=claim.reimburser_id,
        amount_expected_minor=claim.amount_expected_minor,
        amount_received_minor=claim.amount_received_minor,
        amount_pending_minor=pending_minor,
        status=claim.status,
        due_date=claim.due_date,
        created_at=claim.created_at,
    )


@router.post("/claims", response_model=ClaimOut, status_code=status.HTTP_201_CREATED)
def create_claim_endpoint(
    payload: ClaimCreatePayload,
    db: Session = Depends(get_db),
) -> ClaimOut:
    try:
        claim = create_claim(db, payload)
    except ReimbursementValidationError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    return _claim_to_out(claim)


@router.get("/claims", response_model=list[ClaimOut])
def list_claims_endpoint(db: Session = Depends(get_db)) -> list[ClaimOut]:
    claims = list_claims(db)
    return [_claim_to_out(claim) for claim in claims]


@router.post("/receipts", response_model=ReceiptResultOut)
def record_receipt_endpoint(
    payload: ReceiptCreatePayload,
    db: Session = Depends(get_db),
) -> ReceiptResultOut:
    allocations, unapplied_credit_minor = record_receipt(db, payload)
    return ReceiptResultOut(
        reimburser_id=payload.reimburser_id,
        allocations=[
            ReceiptAllocationOut(
                claim_id=allocation.claim_id,
                amount_allocated_minor=allocation.amount_allocated_minor,
            )
            for allocation in allocations
        ],
        unapplied_credit_minor=unapplied_credit_minor,
    )


@router.get("/credits/{reimburser_id}", response_model=CreditOut)
def get_credit_endpoint(reimburser_id: str, db: Session = Depends(get_db)) -> CreditOut:
    return CreditOut(
        reimburser_id=reimburser_id,
        unapplied_credit_minor=get_credit_minor(db, reimburser_id),
    )
