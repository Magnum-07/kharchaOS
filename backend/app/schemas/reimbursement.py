from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.reimbursement_claim import ClaimStatus


class ClaimCreatePayload(BaseModel):
    transaction_id: int = Field(gt=0)
    reimburser_id: str = Field(min_length=1, max_length=120)
    amount_expected_minor: int = Field(gt=0)
    due_date: Optional[date] = None


class ClaimOut(BaseModel):
    id: int
    transaction_id: int
    reimburser_id: str
    amount_expected_minor: int
    amount_received_minor: int
    amount_pending_minor: int
    status: ClaimStatus
    due_date: Optional[date]
    created_at: datetime


class ReceiptCreatePayload(BaseModel):
    reimburser_id: str = Field(min_length=1, max_length=120)
    amount_received_minor: int = Field(gt=0)


class ReceiptAllocationOut(BaseModel):
    claim_id: int
    amount_allocated_minor: int


class ReceiptResultOut(BaseModel):
    reimburser_id: str
    allocations: List[ReceiptAllocationOut]
    unapplied_credit_minor: int


class CreditOut(BaseModel):
    reimburser_id: str
    unapplied_credit_minor: int
