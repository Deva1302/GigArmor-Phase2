from pydantic import BaseModel
from typing import Optional


class ClaimCreate(BaseModel):
    worker_id: int
    trigger_type: str      # rainfall | aqi | heatwave | traffic | curfew
    trigger_detail: str
    zone_id: str
    amount: float
    gps_verified: bool = False
    auto_triggered: bool = True


class ClaimStatusUpdate(BaseModel):
    status: str            # pending | paid | flagged | rejected
    paid_at: Optional[str] = None
