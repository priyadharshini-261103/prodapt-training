"""
Manual Auto-Renewal Trigger Script
Run this to immediately process auto-renewal for users with 0 days remaining
"""

import sqlite3
import uuid
from datetime import datetime, timedelta

DB_PATH = "mobile_plan_app.db"

# Define plans (same as in working_server.py)
PLANS = [
    {"id": 1, "name": "Basic Plan", "price": 199, "data_gb": 2, "voice_minutes": 300, "sms_count": 100, "validity_days": 28},
    {"id": 2, "name": "Standard Plan", "price": 399, "data_gb": 10, "voice_minutes": 1000, "sms_count": 500, "validity_days": 28},
    {"id": 3, "name": "Premium Plan", "price": 699, "data_gb": 50, "voice_minutes": 9999, "sms_count": 9999, "validity_days": 28},
    {"id": 4, "name": "Unlimited Plan", "price": 999, "data_gb": 100, "voice_minutes": 9999, "sms_count": 9999, "validity_days": 28},
]

def trigger_auto_renewal():
    """Manually trigger auto-renewal for all eligible users"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # Find all users with auto_renew enabled
        cursor.execute('''
            SELECT id, email, full_name, plan_id, plan_expiry_date, 
                   auto_renew_plan_id, preferred_payment_method
            FROM users 
            WHERE auto_renew = 1 
            AND plan_expiry_date IS NOT NULL
        ''')
        
        users = cursor.fetchall()
        
        if not users:
            print("❌ No users found with auto-renewal enabled")
            return
        
        print(f"\n✅ Found {len(users)} user(s) with auto-renewal enabled\n")
        
        for user in users:
            user_id = user['id']
            email = user['email']
            full_name = user['full_name']
            current_plan_id = user['plan_id']
            expiry_date = user['plan_expiry_date']
            auto_renew_plan_id = user['auto_renew_plan_id'] or current_plan_id
            payment_method = user['preferred_payment_method']
            
            # Calculate days until expiry
            if expiry_date:
                expiry_dt = datetime.fromisoformat(expiry_date)
                days_remaining = (expiry_dt - datetime.now()).days
            else:
                days_remaining = "N/A"
            
            print(f"📋 User: {email} ({full_name})")
            print(f"   Plan expires: {expiry_date}")
            print(f"   Days remaining: {days_remaining}")
            
            # Get plan to renew
            plan = next((p for p in PLANS if p['id'] == auto_renew_plan_id), None)
            if not plan:
                print(f"   ❌ Plan {auto_renew_plan_id} not found\n")
                continue
            
            print(f"   🔄 Renewing: {plan['name']} (₹{plan['price']})")
            
            # Create order
            order_id = str(uuid.uuid4())
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('''
                INSERT INTO orders (id, user_id, total_amount, status, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (order_id, user_id, plan['price'], 'completed', created_at))
            
            # Create order item
            order_item_id = str(uuid.uuid4())
            new_expiry = (datetime.now() + timedelta(days=plan['validity_days'])).strftime('%Y-%m-%d %H:%M:%S')
            cursor.execute('''
                INSERT INTO order_items (id, order_id, plan_id, quantity, price, activation_start, activation_end)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (order_item_id, order_id, plan['id'], 1, plan['price'], created_at, new_expiry))
            
            # Update user plan
            cursor.execute('''
                UPDATE users 
                SET plan_id = ?, 
                    plan_expiry_date = ?,
                    data_total_gb = ?,
                    data_used_gb = 0,
                    voice_minutes = ?,
                    sms_count = ?
                WHERE id = ?
            ''', (plan['id'], new_expiry, plan['data_gb'], plan['voice_minutes'], plan['sms_count'], user_id))
            
            # Send notification
            notif_id = str(uuid.uuid4())
            cursor.execute('''
                INSERT INTO notifications (id, user_id, title, message, type, read_status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                notif_id,
                user_id,
                "Plan Auto-Renewed Successfully! 🎉",
                f"Your {plan['name']} plan has been automatically renewed for {plan['validity_days']} days using {payment_method or 'mock payment'}. New expiry: {new_expiry}",
                "success",
                False
            ))
            
            print(f"   ✅ Renewed successfully!")
            print(f"   📅 New expiry: {new_expiry}")
            print(f"   📧 Notification sent\n")
        
        conn.commit()
        print("✅ All auto-renewals processed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("🔄 MANUAL AUTO-RENEWAL TRIGGER")
    print("=" * 60)
    trigger_auto_renewal()
