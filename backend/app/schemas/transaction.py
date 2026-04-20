from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.transaction import TransactionState


class TransactionPayload(BaseModel):
    amount_minor: Optional[int] = Field(default=None, gt=0)
    account_id: Optional[str] = Field(default=None, min_length=1, max_length=64)
    category: Optional[str] = Field(default=None, min_length=1, max_length=64)
    event_time: Optional[datetime] = None
    merchant: Optional[str] = Field(default=None, max_length=128)
    notes: Optional[str] = Field(default=None, max_length=500)


class TransactionCreateDraft(TransactionPayload):
    pass


class TransactionUpdate(TransactionPayload):
    correction_reason: Optional[str] = Field(default=None, max_length=300)


class TransactionPostPayload(TransactionPayload):
    pass


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount_minor: Optional[int]
    account_id: Optional[str]
    category: Optional[str]
    event_time: Optional[datetime]
    merchant: Optional[str]
    notes: Optional[str]
    state: TransactionState
    created_at: datetime
    updated_at: datetime
