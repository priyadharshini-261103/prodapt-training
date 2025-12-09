from pydantic import BaseModel
from typing import List, Optional

class OrderItem(BaseModel):
    id: str
    plan_id: Optional[int] = None
    addon_id: Optional[int] = None
    quantity: int = 1
    price: float

class Order(BaseModel):
    id: str
    user_id: int
    total_amount: float
    status: str = "pending"
    created_at: str
    items: List[OrderItem] = []

class OrderRequest(BaseModel):
    payment_method: str = "card"
