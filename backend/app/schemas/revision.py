from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel


class RevisionOut(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    reason: Optional[str]
    before: Dict[str, Any]
    after: Dict[str, Any]
    created_at: datetime
