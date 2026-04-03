from pydantic import BaseModel
from typing import Optional


class PolicyCreate(BaseModel):
    worker_id: int
    zone_id: str


class PolicyUpdate(BaseModel):
    status: Optional[str] = None   # active | suspended | cancelled
    zone_id: Optional[str] = None
