from pydantic import BaseModel
from typing import Optional


class WorkerCreate(BaseModel):
    full_name: str
    mobile: str
    platform: str          # Swiggy | Zomato | Both
    rider_id: str
    city: str
    experience: str
    upi_id: str
    aadhaar_last4: str
    zone_id: str
    emergency_contact: Optional[str] = None
    bank_account: Optional[str] = None


class WorkerUpdate(BaseModel):
    mobile: Optional[str] = None
    upi_id: Optional[str] = None
    zone_id: Optional[str] = None
    trust_score: Optional[int] = None
    status: Optional[str] = None
