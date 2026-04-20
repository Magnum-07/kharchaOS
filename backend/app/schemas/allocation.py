from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field

from app.models.transaction_component import ComponentKind
from app.schemas.transaction import TransactionOut


class AllocationComponentIn(BaseModel):
    kind: ComponentKind
    amount_minor: int = Field(gt=0)


class AllocationPayload(BaseModel):
    components: List[AllocationComponentIn] = Field(min_length=1)


class AllocationComponentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: ComponentKind
    amount_minor: int


class AllocationOut(BaseModel):
    transaction: TransactionOut
    components: List[AllocationComponentOut]
