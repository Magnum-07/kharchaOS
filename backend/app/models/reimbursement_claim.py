from __future__ import annotations

from datetime import date, datetime
from enum import Enum as PyEnum
from typing import List, Optional

from sqlalchemy import Date, DateTime, Enum as SQLAlchemyEnum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class ClaimStatus(str, PyEnum):
    PENDING = "pending"
    PARTIAL = "partial"
    SETTLED = "settled"


class ReimbursementClaim(Base):
    __tablename__ = "reimbursement_claims"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(
        ForeignKey("transactions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reimburser_id: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    amount_expected_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_received_minor: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[ClaimStatus] = mapped_column(
        SQLAlchemyEnum(ClaimStatus),
        nullable=False,
        default=ClaimStatus.PENDING,
    )
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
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
    allocations: Mapped[List["ReceiptAllocation"]] = relationship(
        "ReceiptAllocation",
        back_populates="claim",
        cascade="all, delete-orphan",
    )
