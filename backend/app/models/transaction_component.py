from __future__ import annotations

from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models import Base


class ComponentKind(str, PyEnum):
    PERSONAL = "personal"
    SHARED = "shared"
    REIMBURSABLE = "reimbursable"


class TransactionComponent(Base):
    __tablename__ = "transaction_components"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(
        ForeignKey("transactions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    kind: Mapped[ComponentKind] = mapped_column(SQLAlchemyEnum(ComponentKind), nullable=False)
    amount_minor: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    transaction = relationship("Transaction", back_populates="components")
