from __future__ import annotations

from datetime import datetime
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class TransactionState(str, PyEnum):
    DRAFT = "draft"
    POSTED_PENDING_ALLOCATION = "posted_pending_allocation"
    POSTED_ALLOCATED = "posted_allocated"
    VOIDED = "voided"


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    amount_minor: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    account_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    event_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    merchant: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    state: Mapped[TransactionState] = mapped_column(
        SQLAlchemyEnum(TransactionState),
        nullable=False,
        default=TransactionState.DRAFT,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    components: Mapped[List["TransactionComponent"]] = relationship(
        "TransactionComponent",
        back_populates="transaction",
        cascade="all, delete-orphan",
    )
