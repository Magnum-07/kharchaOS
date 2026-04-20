from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class UnappliedCredit(Base):
    __tablename__ = "unapplied_credits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reimburser_id: Mapped[str] = mapped_column(String(120), nullable=False, unique=True, index=True)
    amount_minor: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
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
