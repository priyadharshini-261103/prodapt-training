from pydantic import BaseModel
from typing import Optional

class Notification(BaseModel):
    id: str
    user_id: int
    title: str
    message: str
    type: str  # info, warning, error
    read: bool = False
    created_at: str
