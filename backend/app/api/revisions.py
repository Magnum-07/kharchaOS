from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.revision import RevisionOut
from app.services.revision_service import list_revisions

router = APIRouter(prefix="/revisions", tags=["revisions"])


@router.get("", response_model=list[RevisionOut])
def get_revisions(
    entity_type: str = Query(..., min_length=1),
    entity_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
) -> list[RevisionOut]:
    records = list_revisions(db, entity_type=entity_type, entity_id=entity_id)
    return [
        RevisionOut(
            id=item.id,
            entity_type=item.entity_type,
            entity_id=item.entity_id,
            reason=item.reason,
            before=item.before_state,
            after=item.after_state,
            created_at=item.created_at,
        )
        for item in records
    ]
