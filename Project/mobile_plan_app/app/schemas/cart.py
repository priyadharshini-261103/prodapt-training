from pydantic import BaseModel
from typing import Optional

class CartItem(BaseModel):
    id: str
    plan_id: Optional[int] = None
    addon_id: Optional[int] = None
    quantity: int = 1
    price: float

class CartItemRequest(BaseModel):
    plan_id: Optional[int] = None
    addon_id: Optional[int] = None
    quantity: int = 1
