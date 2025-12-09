from pydantic import BaseModel
from typing import List, Optional

class Plan(BaseModel):
    id: int
    name: str
    price: float
    data_gb: int
    voice_minutes: int
    sms_count: int
    validity_days: int
    features: List[str]
    category: str

class Addon(BaseModel):
    id: int
    name: str
    price: float
    data_gb: Optional[int] = None
    voice_minutes: Optional[int] = None
    sms_count: Optional[int] = None
    validity_days: int = 30
    description: str
