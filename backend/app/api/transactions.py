from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transaction import Transaction
from app.schemas.transaction import (
    TransactionCreateDraft,
    TransactionOut,
    TransactionPostPayload,
    TransactionUpdate,
)
from app.services.transaction_service import (
    TransactionValidationError,
    create_draft,
    post_transaction,
    update_transaction,
    void_transaction,
)

router = APIRouter(prefix="/transactions", tags=["transactions"])


def _get_transaction_or_404(db: Session, transaction_id: int) -> Transaction:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
    return transaction


@router.post("/draft", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_draft_transaction(payload: TransactionCreateDraft, db: Session = Depends(get_db)) -> Transaction:
    return create_draft(db, payload)


@router.patch("/{transaction_id}", response_model=TransactionOut)
def edit_transaction(
    transaction_id: int,
    payload: TransactionUpdate,
    db: Session = Depends(get_db),
) -> Transaction:
    transaction = _get_transaction_or_404(db, transaction_id)
    try:
        return update_transaction(db, transaction, payload)
    except TransactionValidationError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.post("/{transaction_id}/post", response_model=TransactionOut)
def post_now(
    transaction_id: int,
    payload: TransactionPostPayload,
    db: Session = Depends(get_db),
) -> Transaction:
    transaction = _get_transaction_or_404(db, transaction_id)
    try:
        return post_transaction(db, transaction, payload)
    except TransactionValidationError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error


@router.post("/{transaction_id}/void", response_model=TransactionOut)
def void_existing_transaction(transaction_id: int, db: Session = Depends(get_db)) -> Transaction:
    transaction = _get_transaction_or_404(db, transaction_id)
    return void_transaction(db, transaction)


@router.get("", response_model=list[TransactionOut])
def list_transactions(db: Session = Depends(get_db)) -> list[Transaction]:
    return db.query(Transaction).order_by(Transaction.id.desc()).all()
