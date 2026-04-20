from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transaction import Transaction
from app.schemas.allocation import AllocationOut, AllocationPayload
from app.services.allocation_service import AllocationValidationError, save_allocation

router = APIRouter(prefix="/transactions", tags=["allocations"])


@router.post("/{transaction_id}/allocation", response_model=AllocationOut)
def allocate_transaction(
    transaction_id: int,
    payload: AllocationPayload,
    db: Session = Depends(get_db),
) -> AllocationOut:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")

    try:
        saved_transaction, components = save_allocation(db, transaction, payload)
    except AllocationValidationError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

    return AllocationOut(transaction=saved_transaction, components=components)
