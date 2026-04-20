from __future__ import annotations

from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class PreBalanceSource(str, PyEnum):
    AUTO = "auto"
    OVERRIDE = "override"


class SharedParticipant(Base):
    __tablename__ = "shared_participants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    shared_expense_id: Mapped[int] = mapped_column(
        ForeignKey("shared_expenses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    is_you: Mapped[bool] = mapped_column(nullable=False, default=False)
    share_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    contribution_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    pre_balance_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    pre_balance_source: Mapped[PreBalanceSource] = mapped_column(
        SQLAlchemyEnum(PreBalanceSource),
        nullable=False,
    )
    override_reason: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    event_cash_in_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    post_balance_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    shared_expense = relationship("SharedExpense", back_populates="participants")
