from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models.revision_log import RevisionLog


def serialize_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def log_revision(
    db: Session,
    *,
    entity_type: str,
    entity_id: int,
    before_state: Dict[str, Any],
    after_state: Dict[str, Any],
    reason: Optional[str],
) -> RevisionLog:
    record = RevisionLog(
        entity_type=entity_type,
        entity_id=entity_id,
        reason=reason,
        before_state={key: serialize_value(value) for key, value in before_state.items()},
        after_state={key: serialize_value(value) for key, value in after_state.items()},
    )
    db.add(record)
    db.flush()
    return record


def list_revisions(db: Session, *, entity_type: str, entity_id: int) -> list[RevisionLog]:
    return (
        db.query(RevisionLog)
        .filter(RevisionLog.entity_type == entity_type, RevisionLog.entity_id == entity_id)
        .order_by(RevisionLog.id.desc())
        .all()
    )
