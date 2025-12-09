from app.database import SessionLocal
from app.models.order import Order
from datetime import datetime, timedelta
from app.workers.tasks import notify_plan_expiry

def check_plan_expiry():
    db = SessionLocal()
    # Suppose plans are 30 days validity
    today = datetime.utcnow()
    expiry_threshold = today + timedelta(days=5)
    orders = db.query(Order).filter(Order.status=="completed").all()
    for order in orders:
        expiry_date = order.created_at + timedelta(days=30)
        days_left = (expiry_date - today).days
        if 0 < days_left <= 5:
            notify_plan_expiry.delay(user_id=order.user_id, plan_name="Plan Name", days_left=days_left)
    db.close()
    