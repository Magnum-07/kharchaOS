from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class SharedExpense(Base):
    __tablename__ = "shared_expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    total_amount_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    linked_transaction_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    collectible_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    intrinsic_expense_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    effective_burden_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    participants: Mapped[List["SharedParticipant"]] = relationship(
        "SharedParticipant",
        back_populates="shared_expense",
        cascade="all, delete-orphan",
    )
