from pydantic import BaseModel
from typing import Optional

class DetectionIn(BaseModel):
    lat: float
    lng: float
    severity: Optional[float] = None   # 0-10, random/mock if not given
    risk: Optional[float] = None
    isolation: Optional[float] = None
    waiting_time: Optional[float] = None

class SOSIn(BaseModel):
    lat: float
    lng: float
    message: str = "SOS"
