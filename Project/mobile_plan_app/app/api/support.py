"""
Support and Help API
Provides ticketing system and FAQ
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.database import get_db_connection
from app.utils.auth import get_current_user
from app.utils.notifications import create_notification

router = APIRouter(prefix="/api/support", tags=["Support"])

class TicketCreate(BaseModel):
    subject: str
    category: str  # billing, technical, plan_inquiry, complaint, other
    description: str
    priority: Optional[str] = "medium"  # low, medium, high

class TicketUpdate(BaseModel):
    status: Optional[str] = None  # open, in_progress, resolved, closed
    admin_response: Optional[str] = None

@router.post("/tickets")
async def create_ticket(
    ticket: TicketCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new support ticket"""
    
    if not ticket.subject or len(ticket.subject) < 5:
        raise HTTPException(
            status_code=400,
            detail="Subject must be at least 5 characters long"
        )
    
    if ticket.category not in ["billing", "technical", "plan_inquiry", "complaint", "other"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid category"
        )
    
    if ticket.priority not in ["low", "medium", "high"]:
        ticket.priority = "medium"
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Create ticket
        cursor.execute('''
            INSERT INTO support_tickets 
            (user_id, subject, category, description, priority, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'open', ?)
        ''', (
            current_user['id'],
            ticket.subject,
            ticket.category,
            ticket.description,
            ticket.priority,
            datetime.now().isoformat()
        ))
        
        ticket_id = cursor.lastrowid
        conn.commit()
        
        # Create notification
        create_notification(
            conn,
            current_user['id'],
            "support_ticket_created",
            f"Your support ticket #{ticket_id} has been created. We'll respond within 24 hours.",
            {"ticket_id": ticket_id, "subject": ticket.subject}
        )
        
        return {
            "ticket_id": ticket_id,
            "message": "Support ticket created successfully",
            "estimated_response_time": "24 hours"
        }

@router.get("/tickets")
async def get_tickets(
    status: Optional[str] = None,
    category: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get all support tickets for current user"""
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM support_tickets WHERE user_id = ?"
        params = [current_user['id']]
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query, params)
        
        tickets = []
        for row in cursor.fetchall():
            tickets.append({
                "id": row[0],
                "subject": row[2],
                "category": row[3],
                "description": row[4],
                "priority": row[5],
                "status": row[6],
                "admin_response": row[7],
                "created_at": row[8],
                "updated_at": row[9]
            })
        
        return {
            "tickets": tickets,
            "total": len(tickets)
        }

@router.get("/tickets/{ticket_id}")
async def get_ticket(
    ticket_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Get details of a specific ticket"""
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM support_tickets 
            WHERE id = ? AND user_id = ?
        ''', (ticket_id, current_user['id']))
        
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        return {
            "id": row[0],
            "user_id": row[1],
            "subject": row[2],
            "category": row[3],
            "description": row[4],
            "priority": row[5],
            "status": row[6],
            "admin_response": row[7],
            "created_at": row[8],
            "updated_at": row[9]
        }

@router.put("/tickets/{ticket_id}")
async def update_ticket(
    ticket_id: int,
    update: TicketUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a ticket (user can only update status to closed)"""
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verify ticket ownership
        cursor.execute('''
            SELECT status FROM support_tickets 
            WHERE id = ? AND user_id = ?
        ''', (ticket_id, current_user['id']))
        
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Users can only close their own tickets
        if update.status and update.status != "closed":
            raise HTTPException(
                status_code=403,
                detail="Users can only close tickets"
            )
        
        if update.status == "closed":
            cursor.execute('''
                UPDATE support_tickets 
                SET status = 'closed', updated_at = ?
                WHERE id = ?
            ''', (datetime.now().isoformat(), ticket_id))
            
            conn.commit()
            
            return {"message": "Ticket closed successfully"}
        
        raise HTTPException(status_code=400, detail="No valid update provided")

@router.get("/faq")
async def get_faq(category: Optional[str] = None):
    """Get frequently asked questions"""
    
    faqs = [
        {
            "id": 1,
            "category": "billing",
            "question": "How do I pay my bill?",
            "answer": "You can pay your bill through our app using Credit Card, Debit Card, UPI, Net Banking, or Wallet. Go to Profile > Payment Methods to add a payment method."
        },
        {
            "id": 2,
            "category": "billing",
            "question": "When will I be charged?",
            "answer": "You'll be charged immediately when you purchase or renew a plan. For postpaid plans, billing happens at the end of your billing cycle."
        },
        {
            "id": 3,
            "category": "technical",
            "question": "Why is my data not working?",
            "answer": "Check if you have data balance remaining, ensure mobile data is enabled in settings, and verify APN settings. If issue persists, restart your device."
        },
        {
            "id": 4,
            "category": "technical",
            "question": "How do I check my data balance?",
            "answer": "You can check your data balance on the Dashboard page of the app. It shows real-time usage of data, voice, and SMS."
        },
        {
            "id": 5,
            "category": "plan_inquiry",
            "question": "Can I change my plan?",
            "answer": "Yes, you can upgrade or change your plan anytime. Go to Browse Plans, select a new plan, and complete the purchase. Your current plan will be replaced."
        },
        {
            "id": 6,
            "category": "plan_inquiry",
            "question": "What happens to unused data?",
            "answer": "Unused data typically expires at the end of your plan validity. However, some plans offer data rollover - check your plan details."
        },
        {
            "id": 7,
            "category": "plan_inquiry",
            "question": "Can I customize my plan?",
            "answer": "Yes! Go to Customize Plan page to build a plan that matches your needs. Choose your data, voice, SMS, and validity options."
        },
        {
            "id": 8,
            "category": "account",
            "question": "How do I change my password?",
            "answer": "Go to Profile > Change Password. Enter your current password and new password to update."
        },
        {
            "id": 9,
            "category": "account",
            "question": "I forgot my password. What should I do?",
            "answer": "On the login page, click 'Forgot Password'. Enter your email, and we'll send you an OTP to reset your password."
        },
        {
            "id": 10,
            "category": "other",
            "question": "How do I contact customer support?",
            "answer": "You can create a support ticket through Support > Create Ticket, email us at support@mobileplan.com, or call our helpline at 1800-XXX-XXXX."
        },
        {
            "id": 11,
            "category": "plan_inquiry",
            "question": "Do you offer family plans?",
            "answer": "Yes, we offer family plans that allow you to add multiple connections at discounted rates. Check our Family Plans section for details."
        },
        {
            "id": 12,
            "category": "billing",
            "question": "Can I get a refund?",
            "answer": "Refunds are processed for eligible cases within 7 days of purchase. Contact support with your order details to initiate a refund request."
        }
    ]
    
    if category:
        faqs = [faq for faq in faqs if faq["category"] == category]
    
    return {
        "faqs": faqs,
        "categories": ["billing", "technical", "plan_inquiry", "account", "other"],
        "total": len(faqs)
    }

@router.get("/categories")
async def get_support_categories():
    """Get available support ticket categories"""
    
    return {
        "categories": [
            {
                "id": "billing",
                "name": "Billing & Payments",
                "description": "Questions about bills, payments, refunds"
            },
            {
                "id": "technical",
                "name": "Technical Issues",
                "description": "Network, connectivity, device issues"
            },
            {
                "id": "plan_inquiry",
                "name": "Plan Inquiry",
                "description": "Questions about plans, features, upgrades"
            },
            {
                "id": "complaint",
                "name": "Complaint",
                "description": "Service complaints and feedback"
            },
            {
                "id": "other",
                "name": "Other",
                "description": "General inquiries"
            }
        ]
    }

@router.get("/contact-info")
async def get_contact_info():
    """Get customer support contact information"""
    
    return {
        "phone": {
            "customer_care": "1800-XXX-XXXX",
            "toll_free": True,
            "hours": "24/7"
        },
        "email": {
            "general_support": "support@mobileplan.com",
            "billing": "billing@mobileplan.com",
            "technical": "tech@mobileplan.com"
        },
        "chat": {
            "available": True,
            "hours": "Mon-Sat, 9 AM - 9 PM"
        },
        "social_media": {
            "facebook": "facebook.com/mobileplan",
            "twitter": "@mobileplan",
            "instagram": "@mobileplan"
        },
        "response_times": {
            "email": "Within 24 hours",
            "phone": "Immediate",
            "ticket": "Within 24 hours",
            "chat": "Within 5 minutes"
        }
    }
