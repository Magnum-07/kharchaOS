from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class ReceiptAllocation(Base):
    __tablename__ = "receipt_allocations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    claim_id: Mapped[int] = mapped_column(
        ForeignKey("reimbursement_claims.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reimburser_id: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    amount_allocated_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    receipt_reference: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    claim = relationship("ReimbursementClaim", back_populates="allocations")
