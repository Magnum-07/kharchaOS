from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.shared_expense import SharedExpenseCreate, SharedExpenseOut, SharedSummaryOut
from app.services.shared_math_service import (
    SharedExpenseValidationError,
    create_shared_expense,
    get_shared_expense,
)

router = APIRouter(prefix="/shared-expenses", tags=["shared-expenses"])


def _to_response(expense, participants) -> SharedExpenseOut:
    return SharedExpenseOut(
        id=expense.id,
        title=expense.title,
        total_amount_minor=expense.total_amount_minor,
        event_time=expense.event_time,
        linked_transaction_id=expense.linked_transaction_id,
        summary=SharedSummaryOut(
            collectible_minor=expense.collectible_minor,
            intrinsic_expense_minor=expense.intrinsic_expense_minor,
            effective_burden_minor=expense.effective_burden_minor,
        ),
        participants=participants,
    )


@router.post("", response_model=SharedExpenseOut, status_code=status.HTTP_201_CREATED)
def create_shared_expense_endpoint(
    payload: SharedExpenseCreate,
    db: Session = Depends(get_db),
) -> SharedExpenseOut:
    try:
        expense, participants = create_shared_expense(db, payload)
    except SharedExpenseValidationError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    return _to_response(expense, participants)


@router.get("/{expense_id}", response_model=SharedExpenseOut)
def get_shared_expense_endpoint(expense_id: int, db: Session = Depends(get_db)) -> SharedExpenseOut:
    try:
        expense, participants = get_shared_expense(db, expense_id)
    except SharedExpenseValidationError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return _to_response(expense, participants)
