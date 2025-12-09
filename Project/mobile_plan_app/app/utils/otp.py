"""
OTP (One-Time Password) utilities for email and SMS verification
"""
import random
import string
from datetime import datetime, timedelta
import uuid
from app.database import get_db_connection
from app.config import settings

def generate_otp(length: int = 6) -> str:
    """Generate numeric OTP"""
    return ''.join(random.choices(string.digits, k=length))

def create_otp(email: str = None, phone: str = None, otp_type: str = "verification") -> dict:
    """
    Create and store OTP in database
    Returns: dict with otp_id and otp_code
    """
    otp_code = generate_otp(settings.OTP_LENGTH)
    otp_id = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO otp_verifications (id, email, phone, otp_code, otp_type, expires_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (otp_id, email, phone, otp_code, otp_type, expires_at.isoformat()))
        conn.commit()
    
    return {
        "otp_id": otp_id,
        "otp_code": otp_code,
        "expires_at": expires_at
    }

def verify_otp(otp_id: str, otp_code: str) -> bool:
    """
    Verify OTP code
    Returns: True if valid, False otherwise
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT otp_code, expires_at, is_used
            FROM otp_verifications
            WHERE id = ?
        ''', (otp_id,))
        
        result = cursor.fetchone()
        
        if not result:
            return False
        
        stored_otp, expires_at, is_used = result
        
        # Check if already used
        if is_used:
            return False
        
        # Check if expired
        if datetime.now() > datetime.fromisoformat(expires_at):
            return False
        
        # Verify OTP code
        if stored_otp != otp_code:
            return False
        
        # Mark OTP as used
        cursor.execute('''
            UPDATE otp_verifications
            SET is_used = 1
            WHERE id = ?
        ''', (otp_id,))
        conn.commit()
        
        return True

def send_otp_email(email: str, otp_code: str, purpose: str = "verification"):
    """
    Send OTP via email (Mock implementation for development)
    In production, integrate with actual email service (SendGrid, AWS SES, etc.)
    """
    print(f"""
    ═══════════════════════════════════════
    📧 EMAIL OTP NOTIFICATION
    ═══════════════════════════════════════
    To: {email}
    Subject: Your OTP Code for {purpose}
    
    Your OTP code is: {otp_code}
    
    This code will expire in {settings.OTP_EXPIRE_MINUTES} minutes.
    
    If you didn't request this code, please ignore this message.
    ═══════════════════════════════════════
    """)
    
    # TODO: Implement actual email sending
    # Example with SMTP:
    # import smtplib
    # from email.mime.text import MIMEText
    # msg = MIMEText(f"Your OTP code is: {otp_code}")
    # msg['Subject'] = f"Your OTP Code for {purpose}"
    # msg['From'] = settings.EMAIL_FROM
    # msg['To'] = email
    # with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
    #     server.starttls()
    #     server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
    #     server.send_message(msg)
    
    return True

def send_otp_sms(phone: str, otp_code: str, purpose: str = "verification"):
    """
    Send OTP via SMS (Mock implementation for development)
    In production, integrate with actual SMS service (Twilio, AWS SNS, etc.)
    """
    print(f"""
    ═══════════════════════════════════════
    📱 SMS OTP NOTIFICATION
    ═══════════════════════════════════════
    To: {phone}
    Message: Your OTP code for {purpose} is: {otp_code}
    Valid for {settings.OTP_EXPIRE_MINUTES} minutes.
    ═══════════════════════════════════════
    """)
    
    # TODO: Implement actual SMS sending
    # Example with Twilio:
    # from twilio.rest import Client
    # client = Client(account_sid, auth_token)
    # message = client.messages.create(
    #     body=f"Your OTP code is: {otp_code}",
    #     from_=settings.SMS_SENDER_ID,
    #     to=phone
    # )
    
    return True

def cleanup_expired_otps():
    """Clean up expired OTP records (should be called periodically)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM otp_verifications
            WHERE expires_at < ? OR is_used = 1
        ''', (datetime.now().isoformat(),))
        deleted_count = cursor.rowcount
        conn.commit()
        return deleted_count
