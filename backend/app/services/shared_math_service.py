from __future__ import annotations

from typing import List, Tuple

from sqlalchemy.orm import Session

from app.models.shared_expense import SharedExpense
from app.models.shared_participant import PreBalanceSource, SharedParticipant
from app.schemas.shared_expense import SharedExpenseCreate


class SharedExpenseValidationError(ValueError):
    pass


def _derive_pre_balance(db: Session, name: str) -> int:
    last_row = (
        db.query(SharedParticipant)
        .filter(SharedParticipant.name == name, SharedParticipant.is_you.is_(False))
        .order_by(SharedParticipant.id.desc())
        .first()
    )
    return last_row.post_balance_minor if last_row else 0


def _event_cash_in(pre_balance_minor: int, post_balance_minor: int) -> int:
    return max(0, post_balance_minor) - max(0, pre_balance_minor)


def create_shared_expense(
    db: Session,
    payload: SharedExpenseCreate,
) -> Tuple[SharedExpense, List[SharedParticipant]]:
    participants = payload.participants
    you_rows = [item for item in participants if item.is_you]

    if len(you_rows) != 1:
        raise SharedExpenseValidationError("Exactly one participant must be marked as you.")

    total_share = sum(item.share_minor for item in participants)
    total_contribution = sum(item.contribution_minor for item in participants)

    if total_share != payload.total_amount_minor:
        raise SharedExpenseValidationError("Sum of participant shares must match total amount.")

    if total_contribution != payload.total_amount_minor:
        raise SharedExpenseValidationError("Sum of participant contributions must match total amount.")

    participant_rows: List[SharedParticipant] = []

    for item in participants:
        if item.is_you:
            pre_balance_minor = 0
            pre_balance_source = PreBalanceSource.AUTO
            override_reason = None
        elif item.pre_balance_override_minor is not None:
            if not item.override_reason:
                raise SharedExpenseValidationError(
                    "Pre-event balance override reason is required when override is provided."
                )
            pre_balance_minor = item.pre_balance_override_minor
            pre_balance_source = PreBalanceSource.OVERRIDE
            override_reason = item.override_reason
        else:
            pre_balance_minor = _derive_pre_balance(db, item.name)
            pre_balance_source = PreBalanceSource.AUTO
            override_reason = None

        delta_minor = item.share_minor - item.contribution_minor
        post_balance_minor = pre_balance_minor + delta_minor
        event_cash_in_minor = (
            0 if item.is_you else _event_cash_in(pre_balance_minor, post_balance_minor)
        )

        participant_rows.append(
            SharedParticipant(
                name=item.name,
                is_you=item.is_you,
                share_minor=item.share_minor,
                contribution_minor=item.contribution_minor,
                pre_balance_minor=pre_balance_minor,
                pre_balance_source=pre_balance_source,
                override_reason=override_reason,
                event_cash_in_minor=event_cash_in_minor,
                post_balance_minor=post_balance_minor,
            )
        )

    you = next(row for row in participant_rows if row.is_you)
    collectible_minor = sum(row.event_cash_in_minor for row in participant_rows if not row.is_you)
    intrinsic_expense_minor = you.share_minor
    effective_burden_minor = you.contribution_minor - collectible_minor

    expense = SharedExpense(
        title=payload.title,
        total_amount_minor=payload.total_amount_minor,
        event_time=payload.event_time,
        linked_transaction_id=payload.linked_transaction_id,
        collectible_minor=collectible_minor,
        intrinsic_expense_minor=intrinsic_expense_minor,
        effective_burden_minor=effective_burden_minor,
    )
    expense.participants = participant_rows

    db.add(expense)
    db.commit()
    db.refresh(expense)

    saved_participants = (
        db.query(SharedParticipant)
        .filter(SharedParticipant.shared_expense_id == expense.id)
        .order_by(SharedParticipant.id.asc())
        .all()
    )
    return expense, saved_participants


def get_shared_expense(db: Session, expense_id: int) -> Tuple[SharedExpense, List[SharedParticipant]]:
    expense = db.get(SharedExpense, expense_id)
    if expense is None:
        raise SharedExpenseValidationError("Shared expense not found.")

    participants = (
        db.query(SharedParticipant)
        .filter(SharedParticipant.shared_expense_id == expense.id)
        .order_by(SharedParticipant.id.asc())
        .all()
    )
    return expense, participants
