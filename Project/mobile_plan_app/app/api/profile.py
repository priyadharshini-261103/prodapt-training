"""
User Profile API endpoints
Handles profile management, payment methods, and settings
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.database import get_db_connection, hash_password, verify_password
from app.schemas.user import UserResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/profile", tags=["Profile"])

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

class PaymentMethod(BaseModel):
    id: Optional[str] = None
    method_type: str  # upi, credit_card, debit_card, net_banking, wallet
    details: dict  # Method-specific details
    is_default: bool = False

@router.get("", response_model=UserResponse)
async def get_profile(current_user: dict = Depends(get_current_user)):
    """Get user profile"""
    return UserResponse(**current_user)

@router.put("")
async def update_profile(
    profile_data: ProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if profile_data.full_name:
            updates.append("full_name = ?")
            params.append(profile_data.full_name)
        
        if profile_data.phone:
            # Check if phone already exists for another user
            cursor.execute(
                "SELECT id FROM users WHERE phone = ? AND id != ?",
                (profile_data.phone, current_user['id'])
            )
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="Phone number already in use")
            updates.append("phone = ?")
            params.append(profile_data.phone)
        
        if profile_data.address:
            updates.append("address = ?")
            params.append(profile_data.address)
        
        if not updates:
            raise HTTPException(status_code=400, detail="No updates provided")
        
        updates.append("updated_at = ?")
        params.append(datetime.now().isoformat())
        params.append(current_user['id'])
        
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()
        
        return {
            "success": True,
            "message": "Profile updated successfully"
        }

@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: dict = Depends(get_current_user)
):
    """Change user password"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Get current password hash
        cursor.execute(
            "SELECT password_hash FROM users WHERE id = ?",
            (current_user['id'],)
        )
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        
        current_hash = result[0]
        
        # Verify current password
        if not verify_password(password_data.current_password, current_hash):
            raise HTTPException(status_code=400, detail="Current password is incorrect")
        
        # Hash new password
        new_hash = hash_password(password_data.new_password)
        
        # Update password
        cursor.execute('''
            UPDATE users
            SET password_hash = ?, updated_at = ?
            WHERE id = ?
        ''', (new_hash, datetime.now().isoformat(), current_user['id']))
        
        conn.commit()
        
        return {
            "success": True,
            "message": "Password changed successfully"
        }

@router.get("/payment-methods")
async def get_payment_methods(current_user: dict = Depends(get_current_user)):
    """Get saved payment methods (mock implementation)"""
    # In production, this would retrieve from database with encryption
    return {
        "payment_methods": [
            {
                "id": "pm_1",
                "method_type": "upi",
                "details": {"upi_id": "user@upi"},
                "is_default": True
            },
            {
                "id": "pm_2",
                "method_type": "wallet",
                "details": {"wallet_type": "paytm"},
                "is_default": False
            }
        ]
    }

@router.post("/payment-methods")
async def add_payment_method(
    payment_method: PaymentMethod,
    current_user: dict = Depends(get_current_user)
):
    """Add new payment method (mock implementation)"""
    # In production, this would securely store encrypted payment details
    import uuid
    method_id = str(uuid.uuid4())
    
    return {
        "success": True,
        "message": "Payment method added successfully",
        "payment_method_id": method_id
    }

@router.delete("/payment-methods/{method_id}")
async def delete_payment_method(
    method_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete payment method"""
    # In production, this would delete from database
    return {
        "success": True,
        "message": "Payment method deleted successfully"
    }

@router.get("/usage-history")
async def get_usage_history(
    days: int = 30,
    current_user: dict = Depends(get_current_user)
):
    """Get usage history"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT date, data_used_gb, voice_used_minutes, sms_used
            FROM usage_history
            WHERE user_id = ?
            ORDER BY date DESC
            LIMIT ?
        ''', (current_user['id'], days))
        
        history = []
        for row in cursor.fetchall():
            history.append({
                "date": row[0],
                "data_used_gb": row[1],
                "voice_used_minutes": row[2],
                "sms_used": row[3]
            })
        
        return {
            "usage_history": history,
            "total_days": len(history)
        }
