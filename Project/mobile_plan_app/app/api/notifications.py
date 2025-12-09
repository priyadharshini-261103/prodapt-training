"""
Notifications API endpoints
Handles user notifications and preferences
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.database import get_db_connection
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])

class NotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    type: str
    priority: str
    read_status: bool
    action_url: Optional[str]
    created_at: str

class NotificationPreferences(BaseModel):
    notification_email: bool
    notification_sms: bool
    notification_push: bool

@router.get("/", response_model=List[NotificationResponse])
async def get_notifications(
    limit: int = 50,
    unread_only: bool = False,
    current_user: dict = Depends(get_current_user)
):
    """Get user notifications"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        query = '''
            SELECT id, title, message, type, priority, read_status, action_url, created_at
            FROM notifications
            WHERE user_id = ?
        '''
        params = [current_user['id']]
        
        if unread_only:
            query += " AND read_status = 0"
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        notifications = []
        for row in cursor.fetchall():
            notifications.append(NotificationResponse(
                id=row[0],
                title=row[1],
                message=row[2],
                type=row[3],
                priority=row[4],
                read_status=bool(row[5]),
                action_url=row[6],
                created_at=row[7]
            ))
        
        return notifications

@router.get("/unread-count")
async def get_unread_count(current_user: dict = Depends(get_current_user)):
    """Get count of unread notifications"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM notifications
            WHERE user_id = ? AND read_status = 0
        ''', (current_user['id'],))
        
        count = cursor.fetchone()[0]
        return {"unread_count": count}

@router.post("/{notification_id}/mark-read")
async def mark_notification_as_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Mark a notification as read"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verify notification belongs to user
        cursor.execute('''
            SELECT id FROM notifications
            WHERE id = ? AND user_id = ?
        ''', (notification_id, current_user['id']))
        
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Notification not found")
        
        # Mark as read
        cursor.execute('''
            UPDATE notifications
            SET read_status = 1
            WHERE id = ?
        ''', (notification_id,))
        
        conn.commit()
        
        return {
            "success": True,
            "message": "Notification marked as read"
        }

@router.post("/mark-all-read")
async def mark_all_as_read(current_user: dict = Depends(get_current_user)):
    """Mark all notifications as read"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE notifications
            SET read_status = 1
            WHERE user_id = ? AND read_status = 0
        ''', (current_user['id'],))
        
        updated_count = cursor.rowcount
        conn.commit()
        
        return {
            "success": True,
            "message": f"Marked {updated_count} notification(s) as read"
        }

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a notification"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM notifications
            WHERE id = ? AND user_id = ?
        ''', (notification_id, current_user['id']))
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        conn.commit()
        
        return {
            "success": True,
            "message": "Notification deleted"
        }

@router.delete("/")
async def clear_all_notifications(current_user: dict = Depends(get_current_user)):
    """Clear all notifications for user"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM notifications
            WHERE user_id = ?
        ''', (current_user['id'],))
        
        deleted_count = cursor.rowcount
        conn.commit()
        
        return {
            "success": True,
            "message": f"Deleted {deleted_count} notification(s)"
        }

@router.get("/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(current_user: dict = Depends(get_current_user)):
    """Get user's notification preferences"""
    return NotificationPreferences(
        notification_email=bool(current_user.get('notification_email', 1)),
        notification_sms=bool(current_user.get('notification_sms', 1)),
        notification_push=bool(current_user.get('notification_push', 1))
    )

@router.put("/preferences")
async def update_notification_preferences(
    preferences: NotificationPreferences,
    current_user: dict = Depends(get_current_user)
):
    """Update user's notification preferences"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users
            SET notification_email = ?,
                notification_sms = ?,
                notification_push = ?,
                updated_at = ?
            WHERE id = ?
        ''', (
            int(preferences.notification_email),
            int(preferences.notification_sms),
            int(preferences.notification_push),
            datetime.now().isoformat(),
            current_user['id']
        ))
        
        conn.commit()
        
        return {
            "success": True,
            "message": "Notification preferences updated",
            "preferences": preferences
        }
