"""
Test Script for Auto-Renewal Feature
Creates a test user with an expiring plan to verify auto-renewal works correctly
"""

import sqlite3
from datetime import datetime, timedelta
import hashlib

DATABASE_PATH = "mobile_plan_app.db"

def create_test_user():
    """Create a test user with a plan expiring tomorrow"""
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Test user details
    email = "test.renewal@example.com"
    password = "test123"
    full_name = "Test Renewal User"
    phone = "+91-9999888877"
    
    # Hash password
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # Check if user already exists
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    existing = cursor.fetchone()
    
    if existing:
        user_id = existing[0]
        print(f"✅ User already exists with ID: {user_id}")
    else:
        # Create new user
        cursor.execute('''
            INSERT INTO users (email, full_name, phone, password_hash, address, plan_id, account_balance)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (email, full_name, phone, password_hash, "Test Address", 4, 5000.0))
        user_id = cursor.lastrowid
        print(f"✅ Created new user with ID: {user_id}")
    
    # Set plan expiring in 23 hours (tomorrow)
    expiry_date = (datetime.now() + timedelta(hours=23)).strftime('%Y-%m-%d %H:%M:%S')
    
    # Update user with expiring plan
    cursor.execute('''
        UPDATE users 
        SET plan_id = 4,
            plan_expiry_date = ?,
            account_balance = 5000.0,
            data_total_gb = 20.0,
            data_used_gb = 15.0,
            voice_minutes = 500,
            sms_count = 100,
            auto_renew = 0,
            auto_renew_plan_id = NULL
        WHERE id = ?
    ''', (expiry_date, user_id))
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*70)
    print("🎯 TEST USER CREATED SUCCESSFULLY!")
    print("="*70)
    print(f"\n📧 Email: {email}")
    print(f"🔑 Password: {password}")
    print(f"💳 Account Balance: ₹5000.00")
    print(f"📱 Current Plan: Business Plus (ID: 4, Price: ₹499)")
    print(f"⏰ Plan Expires: {datetime.fromisoformat(expiry_date).strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏱️  Time until expiry: ~23 hours")
    print(f"🔄 Auto-Renewal: Disabled (you'll enable this in UI)")
    print("\n" + "="*70)
    print("📋 TESTING STEPS:")
    print("="*70)
    print("\n1️⃣  LOGIN:")
    print(f"   - Go to http://localhost:3000/login")
    print(f"   - Email: {email}")
    print(f"   - Password: {password}")
    
    print("\n2️⃣  GO TO PLAN RENEWAL PAGE:")
    print("   - Click on 'Plan Renewal' in navigation")
    print("   - You should see your current plan (Business Plus)")
    print("   - You should see 'Expires in ~1 day'")
    
    print("\n3️⃣  ENABLE AUTO-RENEWAL:")
    print("   - Toggle the 'Auto-Renewal' switch ON 🔁")
    print("   - Green confirmation box should appear")
    print("   - Click 'Renew Now' button")
    print("   - Plan will be added to cart")
    
    print("\n4️⃣  COMPLETE CHECKOUT:")
    print("   - Go to Cart page")
    print("   - Click 'Checkout'")
    print("   - This will set auto_renew=1 in database")
    
    print("\n5️⃣  VERIFY AUTO-RENEWAL IS ENABLED:")
    print("   Run: python test_auto_renewal.py --check")
    
    print("\n6️⃣  TRIGGER AUTO-RENEWAL (Testing):")
    print("   Run: python test_auto_renewal.py --trigger")
    
    print("\n7️⃣  CHECK RESULTS:")
    print("   Run: python test_auto_renewal.py --verify")
    
    print("\n" + "="*70)
    print("💡 TIP: The background worker checks every hour.")
    print("    Use --trigger to manually test without waiting!")
    print("="*70 + "\n")


def check_user_status():
    """Check the current status of the test user"""
    
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    email = "test.renewal@example.com"
    
    cursor.execute('''
        SELECT id, email, full_name, plan_id, plan_expiry_date, 
               account_balance, auto_renew, auto_renew_plan_id
        FROM users 
        WHERE email = ?
    ''', (email,))
    
    user = cursor.fetchone()
    
    if not user:
        print("❌ Test user not found! Run without --check flag to create user.")
        conn.close()
        return
    
    print("\n" + "="*70)
    print("📊 CURRENT USER STATUS")
    print("="*70)
    print(f"\n👤 User ID: {user['id']}")
    print(f"📧 Email: {user['email']}")
    print(f"👤 Name: {user['full_name']}")
    print(f"💰 Balance: ₹{user['account_balance']:.2f}")
    print(f"\n📱 Plan ID: {user['plan_id']}")
    print(f"⏰ Expiry: {user['plan_expiry_date']}")
    
    if user['plan_expiry_date']:
        expiry = datetime.fromisoformat(user['plan_expiry_date'])
        now = datetime.now()
        hours_until = (expiry - now).total_seconds() / 3600
        print(f"⏱️  Time until expiry: {hours_until:.1f} hours")
    
    auto_renew = bool(user['auto_renew'])
    print(f"\n🔄 Auto-Renewal: {'✅ ENABLED' if auto_renew else '❌ DISABLED'}")
    
    if auto_renew:
        print(f"📋 Auto-Renew Plan ID: {user['auto_renew_plan_id']}")
        print("\n✅ Auto-renewal is ENABLED! Background worker will process this user.")
    else:
        print("\n⚠️  Auto-renewal is DISABLED. Enable it in the UI by:")
        print("   1. Go to Plan Renewal page")
        print("   2. Toggle Auto-Renewal ON")
        print("   3. Click Renew Now")
        print("   4. Complete checkout")
    
    # Check notifications
    cursor.execute('''
        SELECT title, message, type, created_at 
        FROM notifications 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT 5
    ''', (user['id'],))
    
    notifications = cursor.fetchall()
    
    if notifications:
        print("\n" + "="*70)
        print("📬 RECENT NOTIFICATIONS (Last 5)")
        print("="*70)
        for notif in notifications:
            icon = "✅" if notif['type'] == 'success' else "⚠️" if notif['type'] == 'error' else "ℹ️"
            print(f"\n{icon} {notif['title']}")
            print(f"   {notif['message']}")
            print(f"   📅 {notif['created_at']}")
    
    # Check recent orders
    cursor.execute('''
        SELECT id, total_amount, status, created_at 
        FROM orders 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT 3
    ''', (user['id'],))
    
    orders = cursor.fetchall()
    
    if orders:
        print("\n" + "="*70)
        print("🛒 RECENT ORDERS (Last 3)")
        print("="*70)
        for order in orders:
            print(f"\n💳 Order ID: {order['id']}")
            print(f"   Amount: ₹{order['total_amount']:.2f}")
            print(f"   Status: {order['status']}")
            print(f"   Date: {order['created_at']}")
    
    print("\n" + "="*70 + "\n")
    
    conn.close()


def trigger_manual_renewal():
    """Manually trigger auto-renewal for testing (simulates the background worker)"""
    
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    email = "test.renewal@example.com"
    
    # Get user
    cursor.execute('''
        SELECT id, email, full_name, plan_id, plan_expiry_date, 
               auto_renew, auto_renew_plan_id, account_balance
        FROM users 
        WHERE email = ?
    ''', (email,))
    
    user = cursor.fetchone()
    
    if not user:
        print("❌ Test user not found!")
        conn.close()
        return
    
    if not user['auto_renew']:
        print("❌ Auto-renewal is not enabled for this user!")
        print("   Enable it first through the UI or run:")
        print("   python test_auto_renewal.py --enable")
        conn.close()
        return
    
    print("\n🔄 Triggering manual auto-renewal...")
    print(f"👤 User: {user['email']}")
    print(f"💰 Current Balance: ₹{user['account_balance']:.2f}")
    
    # Get plan to renew
    plan_id = user['auto_renew_plan_id'] or user['plan_id']
    
    # Mock plan data (Business Plus - ID 4)
    if plan_id == 4:
        plan_price = 499.0
        plan_name = "Business Plus"
        plan_data_gb = 20
        plan_voice = 1000
        plan_sms = 500
        validity_days = 30
    else:
        print(f"⚠️  Unknown plan ID: {plan_id}")
        conn.close()
        return
    
    print(f"✅ Plan ID {plan_id} found: {plan_name}")
    print(f"💰 Plan Price: ₹{plan_price}")
    print(f"💳 Payment: MOCK (no balance check needed)")
    print(f"📦 Renewing: {plan_name}")
    
    # Create order
    import uuid
    order_id = str(uuid.uuid4())
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute('''
        INSERT INTO orders (id, user_id, total_amount, status, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (order_id, user['id'], plan_price, 'completed', created_at))
    
    print(f"✅ Order created: {order_id}")
    
    # Create order item
    order_item_id = str(uuid.uuid4())
    new_expiry = (datetime.now() + timedelta(days=validity_days)).strftime('%Y-%m-%d %H:%M:%S')
    
    cursor.execute('''
        INSERT INTO order_items (id, order_id, plan_id, quantity, price, activation_start, activation_end)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (order_item_id, order_id, plan_id, 1, plan_price, created_at, new_expiry))
    
    print(f"✅ Order item created")
    
    # Mock payment - no deduction
    print(f"✅ Payment processed (MOCK - balance unchanged)")
    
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
    ''', (plan_id, new_expiry, plan_data_gb, plan_voice, plan_sms, user['id']))
    
    print(f"📱 Plan updated")
    print(f"⏰ New expiry: {datetime.fromisoformat(new_expiry).strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Send success notification
    notif_id = str(uuid.uuid4())
    cursor.execute('''
        INSERT INTO notifications (id, user_id, title, message, type, read_status)
        VALUES (?, ?, ?, ?, ?, 0)
    ''', (
        notif_id,
        user['id'],
        '✅ Auto-Renewal Successful',
        f'Your {plan_name} plan has been automatically renewed for ₹{plan_price}. New expiry: {datetime.fromisoformat(new_expiry).strftime("%B %d, %Y")}',
        'success'
    ))
    
    print(f"📬 Success notification sent")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*70)
    print("✅ AUTO-RENEWAL COMPLETED SUCCESSFULLY!")
    print("="*70)
    print(f"\n💰 Amount: ₹{plan_price} (MOCK PAYMENT)")
    print(f"📱 Plan Renewed: {plan_name}")
    print(f"⏰ Valid Until: {datetime.fromisoformat(new_expiry).strftime('%B %d, %Y')}")
    print(f"💳 Balance: ₹{user['account_balance']:.2f} (unchanged - mock payment)")
    print("\nRun: python test_auto_renewal.py --verify")
    print("To see the updated user status and notifications!")
    print("="*70 + "\n")


def enable_auto_renewal():
    """Enable auto-renewal for the test user"""
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    email = "test.renewal@example.com"
    
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    
    if not user:
        print("❌ Test user not found! Create user first.")
        conn.close()
        return
    
    user_id = user[0]
    
    cursor.execute('''
        UPDATE users 
        SET auto_renew = 1, 
            auto_renew_plan_id = 4
        WHERE id = ?
    ''', (user_id,))
    
    conn.commit()
    conn.close()
    
    print("✅ Auto-renewal ENABLED for test user!")
    print("   Plan ID 4 (Business Plus) will be auto-renewed")
    print("\nRun: python test_auto_renewal.py --trigger")
    print("To manually test the renewal process!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--check":
            check_user_status()
        elif sys.argv[1] == "--trigger":
            trigger_manual_renewal()
        elif sys.argv[1] == "--verify":
            check_user_status()
        elif sys.argv[1] == "--enable":
            enable_auto_renewal()
        else:
            print("❌ Unknown option!")
            print("\nUsage:")
            print("  python test_auto_renewal.py           # Create test user")
            print("  python test_auto_renewal.py --check   # Check user status")
            print("  python test_auto_renewal.py --enable  # Enable auto-renewal")
            print("  python test_auto_renewal.py --trigger # Manually trigger renewal")
            print("  python test_auto_renewal.py --verify  # Verify renewal worked")
    else:
        create_test_user()
