from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Timestamped(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
