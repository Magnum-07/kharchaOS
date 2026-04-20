from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.shared_participant import PreBalanceSource


class SharedParticipantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    is_you: bool = False
    share_minor: int = Field(gt=0)
    contribution_minor: int = Field(ge=0)
    pre_balance_override_minor: Optional[int] = None
    override_reason: Optional[str] = Field(default=None, max_length=300)


class SharedExpenseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    total_amount_minor: int = Field(gt=0)
    event_time: datetime
    linked_transaction_id: Optional[int] = None
    participants: List[SharedParticipantCreate] = Field(min_length=2)


class SharedSummaryOut(BaseModel):
    collectible_minor: int
    intrinsic_expense_minor: int
    effective_burden_minor: int


class SharedParticipantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    is_you: bool
    share_minor: int
    contribution_minor: int
    pre_balance_minor: int
    pre_balance_source: PreBalanceSource
    override_reason: Optional[str]
    event_cash_in_minor: int
    post_balance_minor: int


class SharedExpenseOut(BaseModel):
    id: int
    title: str
    total_amount_minor: int
    event_time: datetime
    linked_transaction_id: Optional[int]
    summary: SharedSummaryOut
    participants: List[SharedParticipantOut]
