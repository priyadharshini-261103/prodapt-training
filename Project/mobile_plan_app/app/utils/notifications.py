"""
Notification utilities for email, SMS, and push notifications
"""
import uuid
from datetime import datetime
from app.database import get_db_connection
from app.config import settings
from typing import Optional

def create_notification(
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "info",
    priority: str = "normal",
    action_url: Optional[str] = None
) -> str:
    """
    Create a notification in the database
    Returns: notification_id
    """
    notification_id = str(uuid.uuid4())
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO notifications (id, user_id, title, message, type, priority, action_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (notification_id, user_id, title, message, notification_type, priority, action_url))
        conn.commit()
    
    # Send actual notifications based on user preferences
    send_notification(user_id, title, message, notification_type)
    
    return notification_id

def send_notification(user_id: int, title: str, message: str, notification_type: str = "info"):
    """
    Send notification via email, SMS, or push based on user preferences
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT email, phone, full_name, notification_email, notification_sms, notification_push
            FROM users WHERE id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        
        if not user:
            return
        
        email, phone, full_name, email_enabled, sms_enabled, push_enabled = user
        
        # Send email notification
        if email_enabled:
            send_email_notification(email, full_name, title, message, notification_type)
        
        # Send SMS notification
        if sms_enabled and notification_type in ['warning', 'urgent', 'expiry']:
            send_sms_notification(phone, title, message)
        
        # Send push notification
        if push_enabled:
            send_push_notification(user_id, title, message, notification_type)

def send_email_notification(email: str, name: str, title: str, message: str, notification_type: str):
    """Send email notification (Mock implementation)"""
    print(f"""
    ═══════════════════════════════════════
    📧 EMAIL NOTIFICATION
    ═══════════════════════════════════════
    To: {email}
    Name: {name}
    Subject: {title}
    Type: {notification_type}
    
    {message}
    
    Best regards,
    Mobile Plan Management Team
    ═══════════════════════════════════════
    """)
    
    # TODO: Implement actual email sending using SMTP or email service
    return True

def send_sms_notification(phone: str, title: str, message: str):
    """Send SMS notification (Mock implementation)"""
    print(f"""
    ═══════════════════════════════════════
    📱 SMS NOTIFICATION
    ═══════════════════════════════════════
    To: {phone}
    
    {title}
    {message}
    
    - Mobile Plan Management
    ═══════════════════════════════════════
    """)
    
    # TODO: Implement actual SMS sending
    return True

def send_push_notification(user_id: int, title: str, message: str, notification_type: str):
    """Send push notification (Mock implementation)"""
    print(f"""
    ═══════════════════════════════════════
    🔔 PUSH NOTIFICATION
    ═══════════════════════════════════════
    User ID: {user_id}
    Title: {title}
    Type: {notification_type}
    
    {message}
    ═══════════════════════════════════════
    """)
    
    # TODO: Implement actual push notification (Firebase, OneSignal, etc.)
    return True

def send_plan_expiry_notification(user_id: int, days_remaining: int, plan_name: str):
    """Send plan expiry notification"""
    if days_remaining <= 3:
        priority = "high"
        notification_type = "urgent"
    elif days_remaining <= 7:
        priority = "high"
        notification_type = "warning"
    else:
        priority = "normal"
        notification_type = "info"
    
    title = f"Plan Expiring in {days_remaining} Days"
    message = f"Your {plan_name} plan will expire in {days_remaining} days. Renew now to avoid service interruption."
    
    create_notification(user_id, title, message, notification_type, priority, "/renewal")

def send_usage_alert_notification(user_id: int, resource_type: str, usage_percent: int, plan_name: str):
    """Send usage alert notification"""
    if usage_percent >= 90:
        priority = "high"
        notification_type = "urgent"
        message = f"ALERT: You've used {usage_percent}% of your {resource_type} in {plan_name}. Consider upgrading."
    elif usage_percent >= 75:
        priority = "normal"
        notification_type = "warning"
        message = f"You've used {usage_percent}% of your {resource_type} in {plan_name}."
    else:
        return  # Don't send notification for low usage
    
    title = f"{resource_type.title()} Usage Alert"
    
    create_notification(user_id, title, message, notification_type, priority, "/dashboard")

def send_order_confirmation_notification(user_id: int, order_id: str, plan_name: str, amount: float):
    """Send order confirmation notification"""
    title = "Order Confirmed!"
    message = f"Your order #{order_id[:8]} for {plan_name} has been confirmed. Amount: ₹{amount:.2f}"
    
    create_notification(user_id, title, message, "success", "high", f"/orders/{order_id}")

def send_plan_activation_notification(user_id: int, plan_name: str, expiry_date: str):
    """Send plan activation notification"""
    title = "Plan Activated!"
    message = f"Your {plan_name} plan has been activated successfully. Valid until {expiry_date}."
    
    create_notification(user_id, title, message, "success", "high", "/dashboard")

def send_payment_success_notification(user_id: int, amount: float, transaction_id: str):
    """Send payment success notification"""
    title = "Payment Successful"
    message = f"Your payment of ₹{amount:.2f} has been processed successfully. Transaction ID: {transaction_id}"
    
    create_notification(user_id, title, message, "success", "normal", "/orders")

def send_promotional_notification(user_id: int, promo_title: str, promo_message: str, action_url: str = None):
    """Send promotional notification"""
    create_notification(user_id, promo_title, promo_message, "promotion", "normal", action_url)
