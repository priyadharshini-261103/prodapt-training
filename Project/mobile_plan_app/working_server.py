from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from contextlib import contextmanager
import sqlite3
import uuid
import hashlib
import jwt
import time
import random
import threading
import re
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from pydantic import BaseModel, Field
import uvicorn

# JWT Configuration
JWT_SECRET_KEY = "your-secret-key-here-change-in-production"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Create FastAPI app
app = FastAPI(title="Mobile Plan API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Usage Simulator - import after app creation
from app.workers.usage_simulator import usage_simulator

@app.on_event("startup")
async def startup_event():
    """Start background tasks on server startup"""
    print("\n🚀 Starting background services...")
    await usage_simulator.start()
    await auto_renewal_worker.start()
    print("✅ All background services started\n")

@app.on_event("shutdown")
async def shutdown_event():
    """Stop background tasks on server shutdown"""
    print("\n🛑 Stopping background services...")
    await usage_simulator.stop()
    await auto_renewal_worker.stop()
    print("✅ All background services stopped\n")

# Security
security = HTTPBearer()

# Database
DATABASE_PATH = "mobile_plan_app.db"

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

# Pydantic models
class User(BaseModel):
    id: int
    email: str
    full_name: str
    phone: str
    address: Optional[str] = None
    plan_id: Optional[int] = None
    account_balance: float = 1500.0
    current_usage: Dict = {}
    plan_expiry_date: Optional[datetime] = None

class Plan(BaseModel):
    id: int
    name: str
    price: float
    data_gb: int
    voice_minutes: int
    sms_count: int
    validity_days: int
    description: str
    category: str = "regular"
    features: List[str] = []

class CartItem(BaseModel):
    id: str
    plan_id: Optional[int] = None
    addon_id: Optional[int] = None
    quantity: int = 1
    price: float

# Mock data - Enhanced with realistic telecom plans
PLANS = [
    # ========== PREPAID PLANS - Budget Plans (Under ₹200) ==========
    Plan(id=1, name="Smart Mini", price=99.0, data_gb=1, voice_minutes=200, sms_count=100, validity_days=28, description="Perfect for light users", category="prepaid", features=["Voice", "SMS", "Basic Data"]),
    Plan(id=2, name="Talk More", price=149.0, data_gb=1, voice_minutes=800, sms_count=100, validity_days=28, description="Talktime pack for voice-heavy users", category="prepaid", features=["Voice Priority", "SMS", "Emergency Data"]),
    Plan(id=3, name="SMS Plus", price=129.0, data_gb=1, voice_minutes=300, sms_count=3000, validity_days=28, description="Unlimited SMS pack", category="prepaid", features=["Unlimited SMS", "Voice", "Basic Data"]),
    
    # ========== PREPAID PLANS - Regular Plans (₹200-₹500) ==========
    Plan(id=4, name="Everyday Value", price=239.0, data_gb=2, voice_minutes=500, sms_count=100, validity_days=28, description="Best value for daily users", category="prepaid", features=["Voice", "SMS", "Data", "Free Roaming"]),
    Plan(id=5, name="Data Lite", price=299.0, data_gb=6, voice_minutes=300, sms_count=100, validity_days=28, description="Data-focused for light browsing", category="prepaid", features=["High Data", "Voice", "SMS", "Streaming"]),
    Plan(id=6, name="Smart Connect", price=399.0, data_gb=12, voice_minutes=1000, sms_count=1000, validity_days=28, description="Balanced plan for regular users", category="prepaid", features=["Voice", "SMS", "Good Data", "Free Roaming"]),
    Plan(id=7, name="Weekend Warrior", price=349.0, data_gb=15, voice_minutes=500, sms_count=100, validity_days=56, description="2-month validity plan", category="prepaid", features=["Extended Validity", "High Data", "Voice", "SMS"]),
    Plan(id=8, name="Voice Champion", price=449.0, data_gb=3, voice_minutes=2500, sms_count=100, validity_days=84, description="3-month talktime pack", category="prepaid", features=["Unlimited Voice", "Long Validity", "SMS", "Basic Data"]),
    
    # ========== PREPAID PLANS - Premium Plans (₹500-₹1000) ==========
    Plan(id=9, name="Data Supreme", price=599.0, data_gb=25, voice_minutes=1000, sms_count=100, validity_days=28, description="Heavy data users", category="prepaid", features=["Unlimited Voice", "SMS", "High-Speed Data", "HD Streaming"]),
    Plan(id=10, name="Unlimited Combo", price=699.0, data_gb=50, voice_minutes=9999, sms_count=9999, validity_days=28, description="True unlimited pack", category="prepaid", features=["Unlimited Voice", "Unlimited SMS", "High Data", "Premium Support"]),
    Plan(id=11, name="Family Share", price=799.0, data_gb=75, voice_minutes=9999, sms_count=9999, validity_days=56, description="Share with family - 2 months", category="prepaid", features=["Unlimited Voice", "Unlimited SMS", "Sharable Data", "Family Benefits"]),
    Plan(id=12, name="Quarterly King", price=899.0, data_gb=40, voice_minutes=3000, sms_count=1000, validity_days=84, description="3-month long validity", category="prepaid", features=["Long Validity", "Voice", "SMS", "Good Data", "Free Roaming"]),
    
    # ========== PREPAID PLANS - Annual & Long-term Plans (₹1000+) ==========
    Plan(id=13, name="Half-Year Hero", price=1399.0, data_gb=100, voice_minutes=6000, sms_count=3000, validity_days=180, description="6-month plan with tons of benefits", category="prepaid", features=["6 Month Validity", "Voice", "SMS", "High Data", "Free Roaming"]),
    Plan(id=14, name="Annual Unlimited", price=2499.0, data_gb=365, voice_minutes=9999, sms_count=9999, validity_days=365, description="Entire year covered - 1GB daily", category="prepaid", features=["1 Year Validity", "Unlimited Voice", "Unlimited SMS", "1GB/Day", "Free Roaming", "Premium Support"]),
    Plan(id=15, name="Mega Annual", price=3999.0, data_gb=730, voice_minutes=9999, sms_count=9999, validity_days=365, description="Ultimate annual plan - 2GB daily", category="prepaid", features=["1 Year Validity", "Unlimited Voice", "Unlimited SMS", "2GB/Day", "International Roaming", "OTT Subscriptions"]),
    
    # ========== POSTPAID PLANS - Essential (₹500-₹1000) ==========
    Plan(id=16, name="Postpaid Starter", price=499.0, data_gb=20, voice_minutes=9999, sms_count=9999, validity_days=30, description="Entry-level postpaid", category="postpaid", features=["Unlimited Voice", "Unlimited SMS", "Bill Convenience", "Credit Facility"]),
    Plan(id=17, name="Postpaid Value", price=699.0, data_gb=40, voice_minutes=9999, sms_count=9999, validity_days=30, description="Best value postpaid", category="postpaid", features=["Unlimited Voice", "Unlimited SMS", "Good Data", "Hotspot", "Bill Payments"]),
    Plan(id=18, name="Postpaid Plus", price=899.0, data_gb=60, voice_minutes=9999, sms_count=9999, validity_days=30, description="Enhanced postpaid with extras", category="postpaid", features=["Unlimited Voice", "Unlimited SMS", "High Data", "Amazon Prime", "Priority Support"]),
    
    # ========== POSTPAID PLANS - Premium (₹1000+) ==========
    Plan(id=19, name="Postpaid Premium", price=1299.0, data_gb=100, voice_minutes=9999, sms_count=9999, validity_days=30, description="Premium postpaid experience", category="postpaid", features=["Unlimited Voice", "Unlimited SMS", "Premium Data", "Netflix", "Disney+ Hotstar", "International Roaming"]),
    Plan(id=20, name="Business Platinum", price=1999.0, data_gb=200, voice_minutes=9999, sms_count=9999, validity_days=30, description="For business professionals", category="postpaid", features=["Unlimited Voice", "Unlimited SMS", "Business Data", "All OTT Apps", "Priority Support", "Cloud Storage", "Conference Calls"]),
    
    # ========== ADD-ONS - Data Packs ==========
    Plan(id=101, name="Data Boost 2GB", price=49.0, data_gb=2, voice_minutes=0, sms_count=0, validity_days=7, description="Quick 2GB data top-up", category="addon", features=["Additional Data", "Instant Activation", "High Speed"]),
    Plan(id=102, name="Data Boost 5GB", price=99.0, data_gb=5, voice_minutes=0, sms_count=0, validity_days=28, description="Extra 5GB data add-on", category="addon", features=["Additional Data", "1 Month", "4G Speed"]),
    Plan(id=103, name="Data Boost 10GB", price=179.0, data_gb=10, voice_minutes=0, sms_count=0, validity_days=28, description="Extra 10GB data add-on", category="addon", features=["Additional Data", "1 Month", "4G Speed"]),
    Plan(id=104, name="Data Mega 50GB", price=699.0, data_gb=50, voice_minutes=0, sms_count=0, validity_days=56, description="Massive data pack - 2 months", category="addon", features=["Huge Data", "2 Months", "High Speed", "HD Streaming"]),
    
    # ========== ADD-ONS - Voice & SMS Packs ==========
    Plan(id=105, name="Talktime 500", price=79.0, data_gb=0, voice_minutes=500, sms_count=100, validity_days=28, description="Extra voice minutes", category="addon", features=["Additional Voice", "SMS Included", "1 Month"]),
    Plan(id=106, name="Talktime Unlimited", price=149.0, data_gb=0, voice_minutes=2000, sms_count=100, validity_days=28, description="Heavy voice usage add-on", category="addon", features=["Unlimited Voice", "SMS", "1 Month"]),
    Plan(id=107, name="SMS Pack 1000", price=29.0, data_gb=0, voice_minutes=0, sms_count=1000, validity_days=28, description="Extra SMS pack", category="addon", features=["Additional SMS", "1 Month", "All Networks"]),
    
    # ========== ADD-ONS - Special Packs ==========
    Plan(id=108, name="Weekend Data Special", price=49.0, data_gb=5, voice_minutes=0, sms_count=0, validity_days=7, description="Weekend only data pack", category="addon", features=["Weekend Only", "High Speed", "7 Days"]),
    Plan(id=109, name="Night Unlimited", price=99.0, data_gb=30, voice_minutes=0, sms_count=0, validity_days=28, description="Unlimited night data (12AM-6AM)", category="addon", features=["Night Only", "Unlimited Speed", "1 Month"]),
    Plan(id=110, name="International Roaming", price=599.0, data_gb=2, voice_minutes=200, sms_count=100, validity_days=7, description="International roaming pack", category="addon", features=["International Roaming", "Data", "Voice", "SMS", "100+ Countries"]),
    Plan(id=111, name="Roaming Asia", price=399.0, data_gb=1, voice_minutes=100, sms_count=50, validity_days=7, description="Asia roaming pack", category="addon", features=["Asia Roaming", "Data", "Voice", "SMS", "Tourist Friendly"]),
    Plan(id=112, name="OTT Entertainment", price=299.0, data_gb=0, voice_minutes=0, sms_count=0, validity_days=30, description="OTT subscription bundle", category="addon", features=["Netflix", "Amazon Prime", "Disney+ Hotstar", "1 Month"]),
]

def init_database():
    """Initialize database tables"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                address TEXT,
                plan_id INTEGER,
                account_balance REAL DEFAULT 1500.0,
                data_used_gb REAL DEFAULT 2.5,
                data_total_gb REAL DEFAULT 10.0,
                voice_minutes INTEGER DEFAULT 500,
                sms_count INTEGER DEFAULT 25,
                plan_expiry_date TEXT,
                auto_renew BOOLEAN DEFAULT 0,
                auto_renew_plan_id INTEGER,
                preferred_payment_method TEXT DEFAULT 'account_balance',
                notification_preferences TEXT DEFAULT '{"usage_alerts":true,"expiry_alerts":true,"email":true,"sms":true,"push":true,"promotional":false}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Cart items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cart_items (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                plan_id INTEGER,
                addon_id INTEGER,
                quantity INTEGER DEFAULT 1,
                price REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                payment_method TEXT DEFAULT 'account_balance',
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Order items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                plan_id INTEGER,
                addon_id INTEGER,
                quantity INTEGER DEFAULT 1,
                price REAL NOT NULL,
                activation_start TEXT,
                activation_end TEXT,
                FOREIGN KEY (order_id) REFERENCES orders (id)
            )
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                type TEXT DEFAULT 'info',
                read_status INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Scheduled activations table for smart plan transitions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scheduled_activations (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                plan_id INTEGER NOT NULL,
                activation_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                status TEXT DEFAULT 'scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Update existing users with realistic data
        cursor.execute('''
            UPDATE users 
            SET account_balance = 1500.0, data_total_gb = 10.0, plan_id = 4, data_used_gb = 9.5, voice_minutes = 500, sms_count = 10
            WHERE account_balance = 0.0 OR data_total_gb = 0.0 OR plan_id IS NULL
        ''')
        
        # Ensure demo user exists with password hash
        demo_password_hash = hashlib.md5("demo123".encode()).hexdigest()
        cursor.execute('''
            INSERT OR IGNORE INTO users (email, full_name, phone, password_hash, plan_id, account_balance, data_total_gb, data_used_gb, voice_minutes, sms_count, plan_expiry_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('demo@example.com', 'Demo User', '9876543210', demo_password_hash, 4, 1500.0, 10.0, 9.5, 500, 10, (datetime.now() + timedelta(days=15)).isoformat()))
        
        # Add comprehensive users with realistic telecom scenarios
        dummy_users = [
            # Test user for Priya - Primary developer account
            ('priya@gmail.com', 'Priya Dharshini', '9876543215', hashlib.md5("pwd123".encode()).hexdigest(), 4, 1500.0, 10.0, 2.5, 500, 25, (datetime.now() + timedelta(days=15)).isoformat()),
            
            # Heavy Data User - Streaming/Gaming enthusiast
            ('alex.gamer@example.com', 'Alex Rodriguez', '9876543211', hashlib.md5("password123".encode()).hexdigest(), 3, 850.0, 25.0, 23.2, 9500, 980, (datetime.now() + timedelta(days=2)).isoformat()),
            
            # Business Professional - High voice usage
            ('sarah.business@example.com', 'Sarah Williams', '9876543212', hashlib.md5("mypass456".encode()).hexdigest(), 7, 2200.0, 50.0, 28.5, 9999, 2500, (datetime.now() + timedelta(days=18)).isoformat()),
            
            # Budget Student - Light usage
            ('mike.student@example.com', 'Mike Chen', '9876543213', hashlib.md5("secure789".encode()).hexdigest(), 1, 800.0, 1.0, 0.3, 120, 15, (datetime.now() + timedelta(days=22)).isoformat()),
            
            # Family User - Moderate balanced usage
            ('emma.family@example.com', 'Emma Thompson', '9876543214', hashlib.md5("family2024".encode()).hexdigest(), 2, 1200.0, 6.0, 3.8, 450, 380, (datetime.now() + timedelta(days=8)).isoformat()),
            
            # Senior Citizen - Voice priority
            ('robert.senior@example.com', 'Robert Davis', '9876543216', hashlib.md5("senior123".encode()).hexdigest(), 5, 1350.0, 2.0, 0.4, 480, 45, (datetime.now() + timedelta(days=25)).isoformat()),
            
            # New Customer - No plan yet, high balance
            ('jennifer.new@example.com', 'Jennifer Kumar', '9876543217', hashlib.md5("newuser2024".encode()).hexdigest(), None, 2000.0, 0.0, 0.0, 0, 0, None),
            
            # Corporate User - Postpaid Premium
            ('david.corp@example.com', 'David Johnson', '9876543218', hashlib.md5("corporate123".encode()).hexdigest(), 8, 3500.0, 100.0, 78.5, 9999, 5000, (datetime.now() + timedelta(days=12)).isoformat()),
            
            # International Traveler - Roaming focused
            ('lisa.travel@example.com', 'Lisa Zhang', '9876543219', hashlib.md5("travel456".encode()).hexdigest(), 6, 1800.0, 20.0, 15.2, 2200, 850, (datetime.now() + timedelta(days=5)).isoformat()),
            
            # Heavy Voice User - Call center employee
            ('mark.voice@example.com', 'Mark Anderson', '9876543220', hashlib.md5("voice789".encode()).hexdigest(), 3, 950.0, 25.0, 8.5, 9800, 450, (datetime.now() + timedelta(days=14)).isoformat()),
            
            # Data Saver - WiFi dependent
            ('amy.saver@example.com', 'Amy Wilson', '9876543221', hashlib.md5("datasaver".encode()).hexdigest(), 1, 600.0, 1.0, 0.1, 50, 8, (datetime.now() + timedelta(days=27)).isoformat()),
            
            # Plan Expiring Soon - Needs renewal
            ('tom.expiring@example.com', 'Tom Martinez', '9876543222', hashlib.md5("expiring123".encode()).hexdigest(), 2, 400.0, 6.0, 5.9, 980, 995, (datetime.now() + timedelta(days=1)).isoformat()),
            
            # Postpaid Premium User - High usage, high balance
            ('sophia.premium@example.com', 'Sophia Lee', '9876543223', hashlib.md5("premium456".encode()).hexdigest(), 7, 4200.0, 50.0, 42.3, 8500, 3200, (datetime.now() + timedelta(days=20)).isoformat()),
            
            # Family Plan Manager - Multiple add-ons
            ('james.manager@example.com', 'James Brown', '9876543224', hashlib.md5("manager789".encode()).hexdigest(), 2, 1600.0, 6.0, 4.1, 650, 520, (datetime.now() + timedelta(days=16)).isoformat()),
            
            # Weekend Heavy User - Irregular pattern
            ('nina.weekend@example.com', 'Nina Patel', '9876543225', hashlib.md5("weekend123".encode()).hexdigest(), 4, 1100.0, 10.0, 7.8, 280, 95, (datetime.now() + timedelta(days=9)).isoformat())
        ]
        
        for user_data in dummy_users:
            cursor.execute('''
                INSERT OR IGNORE INTO users (email, full_name, phone, password_hash, plan_id, account_balance, data_total_gb, data_used_gb, voice_minutes, sms_count, plan_expiry_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', user_data)
        
        # Update demo user's password if missing
        cursor.execute('''
            UPDATE users 
            SET password_hash = ?
            WHERE email = 'demo@example.com' AND (password_hash IS NULL OR password_hash = '' OR password_hash = 'demo_hash')
        ''', (demo_password_hash,))
        
        # Add realistic notifications for demonstration
        notifications_data = [
            # Data usage alerts
            ('notif-001', 2, 'Data Usage Alert', 'You have used 90% of your data allowance. Consider upgrading your plan or adding a data booster.', 'warning', 0, (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-002', 3, 'High Data Usage', 'You are approaching your data limit. 2GB remaining for this month.', 'warning', 1, (datetime.now() - timedelta(hours=5)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # Plan expiry alerts
            ('notif-003', 12, 'Plan Expiring Soon', 'Your current plan expires tomorrow. Renew now to avoid service interruption.', 'urgent', 0, (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-004', 9, 'Plan Expiry Reminder', 'Your plan will expire in 5 days. Time to renew or explore new plans!', 'info', 1, (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # Special offers
            ('notif-005', 4, 'Special Weekend Offer', 'Get 50% off on Weekend Data Pack! Valid till Sunday midnight.', 'offer', 0, (datetime.now() - timedelta(hours=3)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-006', 6, 'International Roaming Pack', 'Planning to travel? Get 30% off on International Roaming Pack this month.', 'offer', 1, (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # Account updates
            ('notif-007', 1, 'Account Balance Low', 'Your account balance is 400. Add money to avoid service interruption.', 'warning', 0, (datetime.now() - timedelta(hours=6)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-008', 8, 'Payment Successful', 'Your plan renewal payment of 799 was successful. Thank you!', 'success', 1, (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # New features
            ('notif-009', 5, 'New Feature: Usage Analytics', 'Check out your detailed usage analytics in the dashboard. Monitor your consumption patterns!', 'info', 0, (datetime.now() - timedelta(hours=8)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-010', 7, 'Family Sharing Available', 'Share your data with family members. Set up family sharing in your account settings.', 'info', 1, (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')),
            
            # System updates
            ('notif-011', 10, 'Network Upgrade Complete', 'Network infrastructure upgraded in your area. Enjoy faster speeds!', 'success', 1, (datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d %H:%M:%S')),
            ('notif-012', 11, 'Maintenance Schedule', 'Scheduled maintenance on Nov 1st, 2-4 AM. Services may be temporarily unavailable.', 'info', 0, (datetime.now() - timedelta(hours=12)).strftime('%Y-%m-%d %H:%M:%S')),
        ]
        
        for notif_data in notifications_data:
            cursor.execute('''
                INSERT OR IGNORE INTO notifications (id, user_id, title, message, type, read_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', notif_data)
        
        # Add sample scheduled activations to demonstrate smart activation logic
        scheduled_activations_data = [
            # User planning to upgrade after current plan expires
            ('sched-001', 12, 3, (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'), (datetime.now() + timedelta(days=32)).strftime('%Y-%m-%d %H:%M:%S'), 'scheduled', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            
            # Business user scheduled for premium upgrade
            ('sched-002', 4, 7, (datetime.now() + timedelta(days=23)).strftime('%Y-%m-%d %H:%M:%S'), (datetime.now() + timedelta(days=53)).strftime('%Y-%m-%d %H:%M:%S'), 'scheduled', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            
            # Family user planning addon activation
            ('sched-003', 14, 102, (datetime.now() + timedelta(days=17)).strftime('%Y-%m-%d %H:%M:%S'), (datetime.now() + timedelta(days=47)).strftime('%Y-%m-%d %H:%M:%S'), 'scheduled', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        ]
        
        for sched_data in scheduled_activations_data:
            cursor.execute('''
                INSERT OR IGNORE INTO scheduled_activations (id, user_id, plan_id, activation_date, expiry_date, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', sched_data)
        
        # Add sample orders to show transaction history
        orders_data = [
            # Recent successful orders
            ('order-001', 1, 1500.0, 'completed', (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-002', 3, 799.0, 'completed', (datetime.now() - timedelta(days=8)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-003', 5, 299.0, 'completed', (datetime.now() - timedelta(days=12)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-004', 8, 1299.0, 'completed', (datetime.now() - timedelta(days=15)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-005', 2, 599.0, 'completed', (datetime.now() - timedelta(days=18)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-006', 6, 199.0, 'completed', (datetime.now() - timedelta(days=22)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-007', 4, 149.0, 'completed', (datetime.now() - timedelta(days=25)).strftime('%Y-%m-%d %H:%M:%S')),
            ('order-008', 9, 499.0, 'completed', (datetime.now() - timedelta(days=28)).strftime('%Y-%m-%d %H:%M:%S')),
        ]
        
        for order_data in orders_data:
            cursor.execute('''
                INSERT OR IGNORE INTO orders (id, user_id, total_amount, status, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', order_data)
        
        # Add order items for the sample orders
        order_items_data = [
            ('item-001', 'order-001', 4, None, 1, 1500.0),  # Data Booster plan
            ('item-002', 'order-002', 7, None, 1, 799.0),   # Postpaid Premium
            ('item-003', 'order-003', 1, None, 1, 149.0),   # Smart Starter + addon
            ('item-004', 'order-003', 101, None, 1, 99.0),  # Data Boost addon
            ('item-005', 'order-003', 105, None, 1, 79.0),  # Voice Booster addon
            ('item-006', 'order-004', 8, None, 1, 1299.0),  # Business Pro
            ('item-007', 'order-005', 3, None, 1, 599.0),   # Unlimited Freedom
            ('item-008', 'order-006', 5, None, 1, 199.0),   # Senior Citizen Special
            ('item-009', 'order-007', 1, None, 1, 149.0),   # Smart Starter
            ('item-010', 'order-008', 6, None, 1, 499.0),   # Postpaid Essential
        ]
        
        for item_data in order_items_data:
            cursor.execute('''
                INSERT OR IGNORE INTO order_items (id, order_id, plan_id, addon_id, quantity, price)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', item_data)
        
        conn.commit()
        
        print("[OK] Database initialized successfully with comprehensive simulation data")
        print("[INFO] Added 15+ realistic user profiles")
        print("[INFO] Added 12 diverse notifications")
        print("[INFO] Added 3 scheduled plan activations")
        print("[INFO] Added 8 sample transaction orders")
        print("[READY] System ready for real-time demonstration")# Initialize database on startup
init_database()

def ensure_order_items_activation_columns():
    """Ensure order_items has activation_start and activation_end columns (SQLite migrations)."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(order_items)")
            cols = {row[1] for row in cursor.fetchall()}
            if "activation_start" not in cols:
                cursor.execute("ALTER TABLE order_items ADD COLUMN activation_start TEXT")
            if "activation_end" not in cols:
                cursor.execute("ALTER TABLE order_items ADD COLUMN activation_end TEXT")
            conn.commit()
    except Exception as e:
        print(f" Migration check failed (order_items): {e}")

# Ensure schema upgrades
ensure_order_items_activation_columns()

# Helper functions for plan recommendations
def get_plan_recommendations(current_user: User = None):
    """Get recommended plans based on user profile and usage"""
    recommendations = {
        "popular": [],
        "data_heavy": [],
        "budget_friendly": [],
        "upgrades": [],
        "addons": []
    }
    
    # Popular plans (most common choices)
    popular_plan_ids = [2, 4, 6]  # Family Connect, Data Booster, Postpaid Essential
    recommendations["popular"] = [p for p in PLANS if p.id in popular_plan_ids and p.category in ["prepaid", "postpaid"]]
    
    # Data heavy plans (high data allowance)
    recommendations["data_heavy"] = sorted([p for p in PLANS if p.data_gb >= 20 and p.category in ["prepaid", "postpaid"]], key=lambda x: x.data_gb, reverse=True)[:3]
    
    # Budget friendly plans
    recommendations["budget_friendly"] = sorted([p for p in PLANS if p.price <= 300 and p.category in ["prepaid", "postpaid"]], key=lambda x: x.price)[:3]
    
    # Add-ons available
    recommendations["addons"] = [p for p in PLANS if p.category == "addon"]
    
    # User-specific upgrades
    if current_user and current_user.plan_id:
        current_plan = next((p for p in PLANS if p.id == current_user.plan_id), None)
        if current_plan:
            # Find upgrade options (higher data, same or better price ratio)
            upgrades = []
            for plan in PLANS:
                if (plan.category == current_plan.category and 
                    plan.data_gb > current_plan.data_gb and 
                    plan.id != current_plan.id):
                    upgrades.append(plan)
            recommendations["upgrades"] = sorted(upgrades, key=lambda x: x.data_gb)[:3]
    
    return recommendations

# JWT Helper Functions
def create_jwt_token(user_id: int, email: str) -> str:
    """Create a JWT token for authenticated user"""
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def decode_jwt_token(token: str) -> dict:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication helper
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    print(f" AUTH: Credentials received: {credentials is not None}")
    
    if not credentials:
        print(" AUTH: No credentials provided")
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = credentials.credentials
    print(f" AUTH: Token length: {len(token) if token else 0}")
    print(f" AUTH: Token preview: {token[:20]}..." if token and len(token) > 20 else f" AUTH: Full token: {token}")
    
    # Handle demo token for backward compatibility
    if token == "demo_token":
        print(" AUTH: Using demo token")
        return User(
            id=1, 
            email="demo@example.com", 
            full_name="Demo User", 
            phone="9876543210",
            plan_id=4, 
            account_balance=1500.0, 
            current_usage={"data_used_gb": 2.5, "data_total_gb": 10.0, "voice_minutes": 500, "sms_count": 25},
            plan_expiry_date=datetime.now() + timedelta(days=30)
        )
    
    try:
        print(" AUTH: Attempting to decode JWT token...")
        # Decode JWT token
        payload = decode_jwt_token(token)
        user_id = payload["user_id"]
        print(f" AUTH: JWT decoded successfully, user_id: {user_id}")
        
        # Find user in database
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, email, full_name, phone, address, plan_id, 
                       account_balance, data_used_gb, data_total_gb, voice_minutes, sms_count, plan_expiry_date
                FROM users 
                WHERE id = ?
            ''', (user_id,))
            
            user_row = cursor.fetchone()
            if user_row:
                print(f" AUTH: User found in database: {user_row['email']}")
                return User(
                    id=user_row['id'],
                    email=user_row['email'],
                    full_name=user_row['full_name'],
                    phone=user_row['phone'],
                    address=user_row['address'],
                    plan_id=user_row['plan_id'],
                    account_balance=user_row['account_balance'],
                    current_usage={
                        "data_used_gb": user_row['data_used_gb'],
                        "data_total_gb": user_row['data_total_gb'],
                        "voice_minutes": user_row['voice_minutes'],
                        "sms_count": user_row['sms_count']
                    },
                    plan_expiry_date=datetime.fromisoformat(user_row['plan_expiry_date']) if user_row['plan_expiry_date'] else None
                )
            else:
                print(f" AUTH: User {user_id} not found in database")
        
        raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        print(f" AUTH: Token validation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=422, detail=f"Token validation error: {str(e)}")

# Request models for authentication
class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    phone: str
    address: Optional[str] = None
    otp: str  # OTP verification required

# API Routes
@app.get("/")
async def root():
    return {"message": "Mobile Plan API is running!", "version": "1.0.0"}

@app.post("/auth/login")
async def login(request: LoginRequest):
    """User login endpoint"""
    try:
        print(f" Login attempt for email: {request.email}")
        print(f" Login password provided: {request.password}")
        
        # Validate input
        if not request.email or not request.password:
            print(" Missing email or password")
            raise HTTPException(status_code=422, detail="Email and password are required")
        
        if "@" not in request.email:
            print(" Invalid email format")
            raise HTTPException(status_code=422, detail="Invalid email format")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Find user by email
            cursor.execute('''
                SELECT id, email, full_name, phone, password_hash, plan_id, account_balance, 
                       data_used_gb, data_total_gb, voice_minutes, sms_count, plan_expiry_date
                FROM users 
                WHERE email = ?
            ''', (request.email,))
            
            user_row = cursor.fetchone()
            
            if not user_row:
                print(f" User not found for email: {request.email}")
                # List all users for debugging
                cursor.execute('SELECT email FROM users')
                all_emails = [row[0] for row in cursor.fetchall()]
                print(f" Available users: {all_emails}")
                raise HTTPException(status_code=401, detail="Invalid email or password")
            
            print(f" User found: {user_row['email']}")
            
            # Simple password check (in production, use proper hashing)
            stored_password = user_row['password_hash']
            print(f" Stored password hash: {stored_password}")
            
            # For all users, check hashed password
            hashed_input = hashlib.md5(request.password.encode()).hexdigest()
            print(f" Input password hash: {hashed_input}")
            
            if stored_password != hashed_input:
                print(f" Password hash mismatch for {request.email}")
                print(f" Expected: {stored_password}")
                print(f" Got: {hashed_input}")
                raise HTTPException(status_code=401, detail="Invalid email or password")
            print(f" User {request.email} authenticated via hash")
            
            # Generate JWT token
            token = create_jwt_token(user_row['id'], user_row['email'])
            
            user_data = {
                "id": user_row['id'],
                "email": user_row['email'],
                "full_name": user_row['full_name'],
                "phone": user_row['phone'],
                "plan_id": user_row['plan_id'],
                "account_balance": user_row['account_balance'],
                "current_usage": {
                    "data_used_gb": user_row['data_used_gb'],
                    "data_total_gb": user_row['data_total_gb'],
                    "voice_minutes": user_row['voice_minutes'],
                    "sms_count": user_row['sms_count']
                }
            }
            
            print(f" User {request.email} logged in successfully")
            
            return {
                "message": "Login successful",
                "token": token,
                "user": user_data
            }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during login")

@app.post("/auth/register")
async def register(request: RegisterRequest):
    """User registration endpoint with OTP verification"""
    try:
        # Verify OTP first
        if request.email not in otp_storage:
            raise HTTPException(status_code=400, detail="OTP not found. Please request OTP first.")
        
        stored_data = otp_storage[request.email]
        
        # Check if OTP expired
        if datetime.now() > stored_data["expires_at"]:
            del otp_storage[request.email]
            raise HTTPException(status_code=400, detail="OTP expired. Please request a new one.")
        
        # Check if OTP matches
        if stored_data["otp"] != request.otp:
            raise HTTPException(status_code=400, detail="Invalid OTP")
        
        # Check if it's registration OTP (not password reset)
        if stored_data.get("type") == "password_reset":
            raise HTTPException(status_code=400, detail="This OTP is for password reset, not registration")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check if user already exists
            cursor.execute('SELECT id FROM users WHERE email = ? OR phone = ?', (request.email, request.phone))
            existing_user = cursor.fetchone()
            
            if existing_user:
                raise HTTPException(status_code=400, detail="User with this email or phone already exists")
            
            # Hash password
            password_hash = hashlib.md5(request.password.encode()).hexdigest()
            
            # Create new user with no plan initially
            cursor.execute('''
                INSERT INTO users (email, full_name, phone, password_hash, address, plan_id, account_balance, data_total_gb, data_used_gb, voice_minutes, sms_count, plan_expiry_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (request.email, request.full_name, request.phone, password_hash, request.address, None, 1500.0, 0.0, 0.0, 0, 0, None))
            
            # Get the new user ID
            user_id = cursor.lastrowid
            
            conn.commit()
        
        # Remove used OTP
        del otp_storage[request.email]
        
        # Generate JWT token
        token = create_jwt_token(user_id, request.email)
        
        user_data = {
            "id": user_id,
            "email": request.email,
            "full_name": request.full_name,
            "phone": request.phone,
            "plan_id": None,
            "account_balance": 1500.0,
            "current_usage": {
                "data_used_gb": 0.0,
                "data_total_gb": 0.0,
                "voice_minutes": 0,
                "sms_count": 0
            }
        }
        
        print(f" New user {request.email} registered successfully")
        
        return {
            "message": "Registration successful",
            "token": token,
            "user": user_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during registration")

# OTP storage (in production, use Redis or database)
otp_storage = {}

class OTPRequest(BaseModel):
    identifier: str  # email or phone
    otp: str

@app.post("/auth/send-otp")
async def send_otp(request: dict):
    """Send OTP for registration verification"""
    try:
        identifier = request.get("identifier")  # email or phone
        
        if not identifier:
            raise HTTPException(status_code=400, detail="Email or phone number required")
        
        # Generate 6-digit OTP
        otp = str(uuid.uuid4().int)[-6:]  # Last 6 digits
        
        # Store OTP (expires in 10 minutes)
        otp_storage[identifier] = {
            "otp": otp,
            "expires_at": datetime.now() + timedelta(minutes=10)
        }
        
        print(f" OTP for {identifier}: {otp}")  # In production, send via SMS/Email
        
        return {
            "message": "OTP sent successfully",
            "otp": otp  # Remove this in production
        }
    
    except Exception as e:
        print(f" Send OTP error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to send OTP")

@app.post("/auth/verify-otp")
async def verify_otp(request: OTPRequest):
    """Verify OTP for registration"""
    try:
        identifier = request.identifier
        otp = request.otp
        
        if identifier not in otp_storage:
            raise HTTPException(status_code=400, detail="OTP not found or expired")
        
        stored_data = otp_storage[identifier]
        
        # Check if OTP expired
        if datetime.now() > stored_data["expires_at"]:
            del otp_storage[identifier]
            raise HTTPException(status_code=400, detail="OTP expired")
        
        # Check if OTP matches
        if stored_data["otp"] != otp:
            raise HTTPException(status_code=400, detail="Invalid OTP")
        
        # Remove used OTP
        del otp_storage[identifier]
        
        return {
            "message": "OTP verified successfully",
            "verified": True
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Verify OTP error: {str(e)}")
        raise HTTPException(status_code=500, detail="OTP verification failed")

@app.post("/auth/forgot-password")
async def forgot_password(request: dict):
    """Send OTP for password reset"""
    try:
        email = request.get("email")
        
        if not email:
            raise HTTPException(status_code=400, detail="Email is required")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
        
        # Generate 6-digit OTP
        otp = str(uuid.uuid4().int)[-6:]
        
        # Store OTP for password reset
        otp_storage[email] = {
            "otp": otp,
            "expires_at": datetime.now() + timedelta(minutes=10),
            "type": "password_reset"
        }
        
        print(f" Password reset OTP for {email}: {otp}")
        
        return {
            "message": "Password reset OTP sent successfully",
            "otp": otp  # Remove this in production
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Forgot password error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to send password reset OTP")

@app.post("/auth/reset-password")
async def reset_password(request: dict):
    """Reset password with OTP verification"""
    try:
        email = request.get("email")
        otp = request.get("otp")
        new_password = request.get("new_password")
        
        if not all([email, otp, new_password]):
            raise HTTPException(status_code=400, detail="Email, OTP, and new password are required")
        
        # Verify OTP
        if email not in otp_storage:
            raise HTTPException(status_code=400, detail="OTP not found or expired")
        
        stored_data = otp_storage[email]
        
        if datetime.now() > stored_data["expires_at"]:
            del otp_storage[email]
            raise HTTPException(status_code=400, detail="OTP expired")
        
        if stored_data["otp"] != otp or stored_data.get("type") != "password_reset":
            raise HTTPException(status_code=400, detail="Invalid OTP")
        
        # Update password
        password_hash = hashlib.md5(new_password.encode()).hexdigest()
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users 
                SET password_hash = ?
                WHERE email = ?
            ''', (password_hash, email))
            
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="User not found")
            
            conn.commit()
        
        # Remove used OTP
        del otp_storage[email]
        
        print(f" Password reset successful for {email}")
        
        return {"message": "Password reset successful"}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Reset password error: {str(e)}")
        raise HTTPException(status_code=500, detail="Password reset failed")

@app.get("/plans")
async def get_plans(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_data: Optional[int] = None,
    sort_by: Optional[str] = None,
    include_recommendations: bool = False,
    current_user: User = Depends(get_current_user)
):
    """Get all available plans with filtering, sorting, and recommendations"""
    filtered_plans = PLANS
    
    # Apply filters
    if category:
        filtered_plans = [p for p in filtered_plans if p.category == category]
    
    if min_price is not None:
        filtered_plans = [p for p in filtered_plans if p.price >= min_price]
    
    if max_price is not None:
        filtered_plans = [p for p in filtered_plans if p.price <= max_price]
    
    if min_data is not None:
        filtered_plans = [p for p in filtered_plans if p.data_gb >= min_data]
    
    # Apply sorting
    if sort_by == "price_low":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.price)
    elif sort_by == "price_high":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.price, reverse=True)
    elif sort_by == "data_high":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.data_gb, reverse=True)
    elif sort_by == "validity":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.validity_days, reverse=True)
    
    # Format response
    response = {
        "plans": [
            {
                "id": plan.id,
                "name": plan.name,
                "price": plan.price,
                "data_gb": plan.data_gb,
                "voice_minutes": plan.voice_minutes,
                "sms_count": plan.sms_count,
                "validity_days": plan.validity_days,
                "description": plan.description,
                "category": plan.category,
                "features": plan.features,
                "is_addon": plan.category == "addon"
            } for plan in filtered_plans
        ],
        "total_count": len(filtered_plans),
        "filters_applied": {
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "min_data": min_data,
            "sort_by": sort_by
        },
        "categories": {
            "prepaid": len([p for p in PLANS if p.category == "prepaid"]),
            "postpaid": len([p for p in PLANS if p.category == "postpaid"]),
            "addon": len([p for p in PLANS if p.category == "addon"])
        }
    }
    
    # Include recommendations if requested
    if include_recommendations:
        recommendations = get_plan_recommendations(current_user)
        response["recommendations"] = {
            "popular": [
                {
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price,
                    "data_gb": plan.data_gb,
                    "category": plan.category,
                    "description": plan.description
                } for plan in recommendations["popular"]
            ],
            "data_heavy": [
                {
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price,
                    "data_gb": plan.data_gb,
                    "category": plan.category,
                    "description": plan.description
                } for plan in recommendations["data_heavy"]
            ],
            "budget_friendly": [
                {
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price,
                    "data_gb": plan.data_gb,
                    "category": plan.category,
                    "description": plan.description
                } for plan in recommendations["budget_friendly"]
            ],
            "upgrades": [
                {
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price,
                    "data_gb": plan.data_gb,
                    "category": plan.category,
                    "description": plan.description
                } for plan in recommendations["upgrades"]
            ],
            "addons": [
                {
                    "id": plan.id,
                    "name": plan.name,
                    "price": plan.price,
                    "data_gb": plan.data_gb,
                    "voice_minutes": plan.voice_minutes,
                    "category": plan.category,
                    "description": plan.description
                } for plan in recommendations["addons"]
            ]
        }
    
    return response

@app.get("/plans/renewal-options")
async def get_renewal_options(current_user: User = Depends(get_current_user)):
    """Get plan renewal options for current user"""
    try:
        print(f" Getting renewal options for user: {current_user.id}")
        print(f" User plan_id: {current_user.plan_id}")
        print(f" User balance: {current_user.account_balance}")
        
        if not current_user.plan_id:
            print(" User has no current plan, showing plan selection")
            return {
                "current_plan": None,
                "renewal_options": [
                    {
                        "plan": {
                            "id": plan.id,
                            "name": plan.name,
                            "price": plan.price,
                            "data": plan.data_gb,
                            "voice": plan.voice_minutes,
                            "sms": plan.sms_count,
                            "validity_days": plan.validity_days,
                            "description": plan.description
                        },
                        "discount": 5,
                        "recommendation": "Popular choice"
                    } for plan in PLANS[:3]
                ],
                "auto_renewal_available": True,
                "message": "Choose your first plan"
            }
        current_plan = next((p for p in PLANS if p.id == current_user.plan_id), None)
        print(f" Current plan found: {current_plan.name if current_plan else 'None'}")
        
        renewal_options = []
        
        for plan in PLANS:
            if plan.data_gb >= current_plan.data_gb if current_plan else True:
                renewal_options.append({
                    "plan": {
                        "id": plan.id,
                        "name": plan.name,
                        "price": plan.price,
                        "data": plan.data_gb,
                        "voice": plan.voice_minutes,
                        "sms": plan.sms_count,
                        "validity_days": plan.validity_days,
                        "description": plan.description
                    },
                    "discount": 10 if current_plan and plan.id == current_plan.id else 5,
                    "recommendation": "Same plan" if current_plan and plan.id == current_plan.id else "Upgrade option"
                })
        
        print(f" Generated {len(renewal_options)} renewal options")
        
        result = {
            "current_plan": {
                "id": current_plan.id,
                "name": current_plan.name,
                "price": current_plan.price,
                "data": current_plan.data_gb,
                "voice": current_plan.voice_minutes,
                "sms": current_plan.sms_count,
                "validity_days": current_plan.validity_days,
                "description": current_plan.description
            } if current_plan else None,
            "renewal_options": renewal_options[:3],
            "auto_renewal_available": True
        }
        
        print(" Renewal options response prepared successfully")
        return result
        
    except Exception as e:
        print(f" Error in get_renewal_options: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to get renewal options: {str(e)}")

@app.get("/plans/{plan_id}")
async def get_plan_details(plan_id: int):
    """Get detailed information about a specific plan"""
    plan = next((p for p in PLANS if p.id == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    return {
        "id": plan.id,
        "name": plan.name,
        "price": plan.price,
        "data_gb": plan.data_gb,
        "voice_minutes": plan.voice_minutes,
        "sms_count": plan.sms_count,
        "validity_days": plan.validity_days,
        "description": plan.description,
        "category": plan.category,
        "features": plan.features,
        "addons": [
            {"id": 1, "name": "Extra 5GB Data", "price": 99, "type": "data"},
            {"id": 2, "name": "Extra 500 Minutes", "price": 49, "type": "voice"},
            {"id": 3, "name": "International Roaming", "price": 199, "type": "roaming"}
        ]
    }

@app.get("/compare/plans")
async def compare_plans(plan_ids: str):
    """Compare multiple plans side by side"""
    try:
        # Parse plan IDs
        ids = [int(id.strip()) for id in plan_ids.split(',') if id.strip()]
        
        if len(ids) < 2:
            raise HTTPException(status_code=400, detail="At least 2 plans required for comparison")
        
        if len(ids) > 4:
            raise HTTPException(status_code=400, detail="Maximum 4 plans can be compared")
        
        # Get plans
        selected_plans = [p for p in PLANS if p.id in ids]
        
        if len(selected_plans) != len(ids):
            raise HTTPException(status_code=404, detail="One or more plans not found")
        
        # Create comparison matrix
        comparison_matrix = {}
        
        # Find best value (price per GB)
        best_value_plan = min(selected_plans, key=lambda p: p.price / max(p.data_gb, 1))
        comparison_matrix['best_value'] = {
            "id": best_value_plan.id,
            "name": best_value_plan.name,
            "value": f"{best_value_plan.price / max(best_value_plan.data_gb, 1):.0f}/GB"
        }
        
        # Find most data
        best_data_plan = max(selected_plans, key=lambda p: p.data_gb)
        comparison_matrix['best_data'] = {
            "id": best_data_plan.id,
            "name": best_data_plan.name,
            "value": f"{best_data_plan.data_gb}GB"
        }
        
        # Find most voice minutes
        best_voice_plan = max(selected_plans, key=lambda p: p.voice_minutes)
        comparison_matrix['best_voice'] = {
            "id": best_voice_plan.id,
            "name": best_voice_plan.name,
            "value": f"{best_voice_plan.voice_minutes} min"
        }
        
        # Find cheapest
        cheapest_plan = min(selected_plans, key=lambda p: p.price)
        comparison_matrix['cheapest'] = {
            "id": cheapest_plan.id,
            "name": cheapest_plan.name,
            "value": f"{cheapest_plan.price}"
        }
        
        # Format plans for comparison
        formatted_plans = []
        for plan in selected_plans:
            formatted_plans.append({
                "id": plan.id,
                "name": plan.name,
                "price": plan.price,
                "data_gb": plan.data_gb,
                "voice_minutes": plan.voice_minutes,
                "sms_count": plan.sms_count,
                "validity_days": plan.validity_days,
                "description": plan.description,
                "category": plan.category,
                "features": plan.features,
                "value_per_gb": round(plan.price / max(plan.data_gb, 1), 2)
            })
        
        return {
            "plans": formatted_plans,
            "comparison_matrix": comparison_matrix,
            "total_plans": len(formatted_plans),
            "summary": {
                "price_range": f"{min(p.price for p in selected_plans)} - {max(p.price for p in selected_plans)}",
                "data_range": f"{min(p.data_gb for p in selected_plans)}GB - {max(p.data_gb for p in selected_plans)}GB",
                "validity_range": f"{min(p.validity_days for p in selected_plans)} - {max(p.validity_days for p in selected_plans)} days"
            }
        }
    
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid plan IDs format")
    except Exception as e:
        print(f" Compare plans error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to compare plans")

@app.get("/search/plans")
async def search_plans(
    q: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_data: Optional[int] = None,
    sort_by: Optional[str] = None
):
    """Search plans by query string and filters"""
    filtered_plans = PLANS
    
    # Apply text search
    if q:
        query_lower = q.lower()
        filtered_plans = [
            p for p in filtered_plans 
            if (query_lower in p.name.lower() or 
                query_lower in p.description.lower() or
                query_lower in p.category.lower() or
                any(query_lower in feature.lower() for feature in p.features))
        ]
    
    # Apply filters (same as regular plans endpoint)
    if category:
        filtered_plans = [p for p in filtered_plans if p.category == category]
    
    if min_price is not None:
        filtered_plans = [p for p in filtered_plans if p.price >= min_price]
    
    if max_price is not None:
        filtered_plans = [p for p in filtered_plans if p.price <= max_price]
    
    if min_data is not None:
        filtered_plans = [p for p in filtered_plans if p.data_gb >= min_data]
    
    # Apply sorting
    if sort_by == "price_low":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.price)
    elif sort_by == "price_high":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.price, reverse=True)
    elif sort_by == "data_high":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.data_gb, reverse=True)
    elif sort_by == "validity":
        filtered_plans = sorted(filtered_plans, key=lambda x: x.validity_days, reverse=True)
    elif sort_by == "relevance" and q:
        # Sort by name match first, then description match
        def relevance_score(plan):
            score = 0
            query_lower = q.lower()
            if query_lower in plan.name.lower():
                score += 10
            if query_lower in plan.description.lower():
                score += 5
            if query_lower in plan.category.lower():
                score += 3
            return score
        filtered_plans = sorted(filtered_plans, key=relevance_score, reverse=True)
    
    return {
        "plans": [
            {
                "id": plan.id,
                "name": plan.name,
                "price": plan.price,
                "data_gb": plan.data_gb,
                "voice_minutes": plan.voice_minutes,
                "sms_count": plan.sms_count,
                "validity_days": plan.validity_days,
                "description": plan.description,
                "category": plan.category,
                "features": plan.features
            } for plan in filtered_plans
        ],
        "total_count": len(filtered_plans),
        "query": q,
        "filters_applied": {
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "min_data": min_data,
            "sort_by": sort_by
        },
        "suggestions": [
            "Try searching for 'unlimited', 'family', 'data', 'voice'",
            "Use filters to narrow down results",
            "Sort by price or data for better results"
        ] if not filtered_plans else []
    }

@app.post("/plans/{plan_id}/customize")
async def customize_plan(plan_id: int, request: dict, current_user: User = Depends(get_current_user)):
    """Customize a plan with extra data/voice/sms and addons"""
    try:
        plan = next((p for p in PLANS if p.id == plan_id), None)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")
        
        # Get customization parameters
        extra_data_gb = request.get("extra_data_gb", 0)
        extra_voice_minutes = request.get("extra_voice_minutes", 0)
        extra_sms = request.get("extra_sms", 0)
        addon_ids = request.get("addon_ids", [])
        
        # Calculate costs (₹15 per GB, ₹0.20 per minute, ₹0.10 per SMS)
        data_cost = extra_data_gb * 15
        voice_cost = extra_voice_minutes * 0.2
        sms_cost = extra_sms * 0.1
        
        # Calculate addon costs
        selected_addons = [a for a in PLANS if a.id in addon_ids and a.category == 'addon']
        addon_cost = sum(addon.price for addon in selected_addons)
        
        # Total price
        total_price = plan.price + data_cost + voice_cost + sms_cost + addon_cost
        
        # Return pricing breakdown
        return {
            "base_price": plan.price,
            "data_cost": data_cost,
            "voice_cost": voice_cost,
            "sms_cost": sms_cost,
            "addon_cost": addon_cost,
            "total_price": total_price,
            "savings_vs_original": 0,  # Calculate if needed
            "total_data": plan.data_gb + extra_data_gb,
            "total_voice": plan.voice_minutes + extra_voice_minutes,
            "total_sms": plan.sms_count + extra_sms
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Plan customization error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to customize plan")

@app.get("/cart")
async def get_cart(current_user: User = Depends(get_current_user)):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, plan_id, addon_id, quantity, price
                FROM cart_items 
                WHERE user_id = ?
            ''', (current_user.id,))
            
            cart_rows = cursor.fetchall()
            cart_items = []
            subtotal = 0
            
            for row in cart_rows:
                # Get plan details
                if row[1]:  # plan_id
                    plan = next((p for p in PLANS if p.id == row[1]), None)
                    if plan:
                        item_price = row[4] * row[3]
                        cart_item = {
                            "id": row[0],
                            "plan_id": plan.id,
                            "plan_name": plan.name,
                            "data_gb": plan.data_gb,
                            "data": plan.data_gb,
                            "voice_minutes": plan.voice_minutes,
                            "voice": plan.voice_minutes,
                            "sms_count": plan.sms_count,
                            "sms": plan.sms_count,
                            "validity": plan.validity_days,
                            "price": row[4],
                            "quantity": row[3],
                            "total_price": item_price,
                            "addons": []
                        }
                        cart_items.append(cart_item)
                        subtotal += item_price
            
            # Calculate summary
            gst = subtotal * 0.18
            service_charge = 10 if subtotal > 0 else 0
            discount = 0
            total = subtotal + gst + service_charge - discount
            
            return {
                "items": cart_items,
                "summary": {
                    "subtotal": subtotal,
                    "gst": gst,
                    "service_charge": service_charge,
                    "discount": discount,
                    "total": total
                },
                "count": len(cart_items)
            }
    
    except Exception as e:
        print(f" Cart retrieval error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while retrieving cart")

@app.post("/cart")
async def add_to_cart(request: dict, current_user: User = Depends(get_current_user)):
    try:
        plan_id = request.get("plan_id")
        addon_id = request.get("addon_id")
        quantity = request.get("quantity", 1)
        auto_renew = request.get("auto_renew", False)
        
        # Input validation
        if not plan_id and not addon_id:
            raise HTTPException(status_code=400, detail="Either plan_id or addon_id is required")
        
        if plan_id and addon_id:
            raise HTTPException(status_code=400, detail="Cannot add both plan and addon in same request")
        
        if not isinstance(quantity, int) or quantity < 1:
            raise HTTPException(status_code=400, detail="Quantity must be a positive integer")
        
        # Validate and get price
        price = 0
        if plan_id:
            plan = next((p for p in PLANS if p.id == plan_id), None)
            if not plan:
                raise HTTPException(status_code=404, detail="Plan not found")
            price = plan.price
        
        # Add item to cart
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # If auto_renew is enabled, update user preferences
            if auto_renew and plan_id:
                cursor.execute('''
                    UPDATE users 
                    SET auto_renew = 1, auto_renew_plan_id = ?
                    WHERE id = ?
                ''', (plan_id, current_user.id))
                print(f"✅ Auto-renewal enabled for user {current_user.id} with plan {plan_id}")
            
            # Check for existing item
            cursor.execute('''
                SELECT id, quantity FROM cart_items 
                WHERE user_id = ? AND plan_id = ? AND addon_id = ?
            ''', (current_user.id, plan_id, addon_id))
            
            existing_item = cursor.fetchone()
            
            if existing_item:
                # Update quantity
                new_quantity = existing_item[1] + quantity
                cursor.execute('''
                    UPDATE cart_items 
                    SET quantity = ?, price = ?
                    WHERE id = ?
                ''', (new_quantity, price, existing_item[0]))
                cart_item_id = existing_item[0]
                message = "Cart item quantity updated"
            else:
                # Insert new item
                cart_item_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO cart_items (id, user_id, plan_id, addon_id, quantity, price)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (cart_item_id, current_user.id, plan_id, addon_id, quantity, price))
                message = "Item added to cart"
            
            conn.commit()
        
        print(f"🛒 Item added/updated in cart for user {current_user.id}")
        
        return {"message": message, "item_id": cart_item_id, "auto_renew_enabled": auto_renew}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Add to cart error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while adding to cart")

@app.delete("/cart/{item_id}")
async def remove_cart_item(item_id: str, current_user: User = Depends(get_current_user)):
    """Remove an item from cart"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Remove the cart item
            cursor.execute('''
                DELETE FROM cart_items 
                WHERE id = ? AND user_id = ?
            ''', (item_id, current_user.id))
            
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Cart item not found")
            
            conn.commit()
        
        print(f" Cart item {item_id} removed for user {current_user.id}")
        
        return {"message": "Item removed from cart successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Remove cart item error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while removing cart item")

@app.delete("/cart")
async def clear_cart(current_user: User = Depends(get_current_user)):
    """Clear all items from cart"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Remove all cart items for the user
            cursor.execute('DELETE FROM cart_items WHERE user_id = ?', (current_user.id,))
            
            conn.commit()
        
        print(f" Cart cleared for user {current_user.id}")
        
        return {"message": "Cart cleared successfully"}
    
    except Exception as e:
        print(f" Clear cart error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while clearing cart")

@app.get("/orders")
async def get_orders(current_user: User = Depends(get_current_user)):
    """Get all orders for the current user"""
    try:
        print(f" Getting orders for user: {current_user.id}")
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Fetch all orders for the user - use simpler query first
            cursor.execute('''
                SELECT id, total_amount, payment_method, status, created_at
                FROM orders 
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (current_user.id,))
            
            orders = []
            for row in cursor.fetchall():
                order_id = row[0]
                
                # Fetch order items with activation dates
                cursor.execute('''
                    SELECT oi.plan_id, oi.addon_id, oi.quantity, oi.price, oi.activation_start, oi.activation_end
                    FROM order_items oi
                    WHERE oi.order_id = ?
                ''', (order_id,))
                
                items = []
                for item_row in cursor.fetchall():
                    plan_id = item_row[0]
                    
                    # Get plan details if exists
                    plan_name = "Unknown Plan"
                    plan_type = "plan"
                    if plan_id:
                        matching_plan = next((p for p in PLANS if p.id == plan_id), None)
                        if matching_plan:
                            plan_name = matching_plan.name
                            plan_type = matching_plan.category if hasattr(matching_plan, 'category') else "plan"
                    
                    items.append({
                        "plan_id": plan_id,
                        "plan_name": plan_name,
                        "plan_type": plan_type,
                        "addon_id": item_row[1],
                        "quantity": item_row[2],
                        "price": float(item_row[3]) if item_row[3] else 0.0,
                        "activation_start": item_row[4],  # ISO format datetime string
                        "activation_end": item_row[5]     # ISO format datetime string
                    })
                
                orders.append({
                    "id": str(order_id),
                    "user_id": int(current_user.id),
                    "total_amount": float(row[1]) if row[1] else 0.0,
                    "payment_method": str(row[2]) if row[2] else "account_balance",
                    "status": str(row[3]) if row[3] else "completed",
                    "created_at": str(row[4]),
                    "items": items
                })
            
            return {"orders": orders}
    
    except Exception as e:
        print(f" Get orders error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to fetch orders")

@app.post("/orders")
async def create_order(current_user: User = Depends(get_current_user)):
    """Create order from cart items with smart activation logic and notifications"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            # Re-fetch latest user state to avoid stale data
            cursor.execute('''
                SELECT plan_id, plan_expiry_date, account_balance FROM users WHERE id = ?
            ''', (current_user.id,))
            user_row = cursor.fetchone()
            db_plan_id = user_row['plan_id'] if user_row else current_user.plan_id
            db_plan_expiry = datetime.fromisoformat(user_row['plan_expiry_date']) if user_row and user_row['plan_expiry_date'] else current_user.plan_expiry_date
            db_balance = user_row['account_balance'] if user_row else current_user.account_balance

            # Get cart items
            cursor.execute('''
                SELECT id, plan_id, addon_id, quantity, price
                FROM cart_items 
                WHERE user_id = ?
            ''', (current_user.id,))
            cart_items = cursor.fetchall()
            if not cart_items:
                raise HTTPException(status_code=400, detail="Cart is empty")

            # Calculate total
            total_amount = sum(item[4] * item[3] for item in cart_items)

            # Mock payment - no balance check needed
            # All payments are simulated as successful

            # Create order
            order_id = str(uuid.uuid4())
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Get payment method from request or use default
            payment_method = 'mock_payment'  # Default for mock payments
            
            cursor.execute('''
                INSERT INTO orders (id, user_id, total_amount, payment_method, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (order_id, current_user.id, total_amount, payment_method, 'completed', created_at))

            plan_activated = False
            activated_plan_name = ""
            addons_activated = []
            activation_messages = []
            ordered_items = []
            now_dt = datetime.now()

            for cart_item in cart_items:
                order_item_id = str(uuid.uuid4())
                # Pre-compute defaults for activation period
                item_activation_start = None
                item_activation_end = None

                # ...existing code...
                ordered_plan = next((p for p in PLANS if p.id == cart_item[1]), None)
                if ordered_plan:
                    ordered_items.append(ordered_plan.name)

                    if ordered_plan.category == 'addon':
                        # Immediate add-on activation
                        if db_plan_id:
                            cursor.execute('''
                                UPDATE users 
                                SET data_total_gb = data_total_gb + ?,
                                    voice_minutes = voice_minutes + ?,
                                    sms_count = sms_count + ?
                                WHERE id = ?
                            ''', (ordered_plan.data_gb, ordered_plan.voice_minutes, ordered_plan.sms_count, current_user.id))
                            addons_activated.append(ordered_plan.name)
                            activation_messages.append(f"{ordered_plan.name} activated immediately and added to your current plan")
                            # Activation period for addon
                            item_activation_start = now_dt.isoformat()
                            item_activation_end = (now_dt + timedelta(days=ordered_plan.validity_days)).isoformat()
                            
                            # Send notification only if usage_alerts is enabled
                            if should_send_notification(cursor, current_user.id, 'usage_alerts'):
                                addon_notif_id = str(uuid.uuid4())
                                cursor.execute('''
                                    INSERT INTO notifications (id, user_id, title, message, type, read_status)
                                    VALUES (?, ?, ?, ?, ?, 0)
                                ''', (
                                    addon_notif_id,
                                    current_user.id,
                                    'Add-on Activated',
                                    f"{ordered_plan.name} is active from {now_dt.strftime('%Y-%m-%d')} to {(now_dt + timedelta(days=ordered_plan.validity_days)).strftime('%Y-%m-%d')}",
                                    'success'
                                ))
                    else:
                        # Base plan: schedule if user has an active plan
                        if db_plan_id and db_plan_expiry and db_plan_expiry > datetime.now():
                            activation_date = db_plan_expiry + timedelta(days=1)
                            expiry_date = activation_date + timedelta(days=ordered_plan.validity_days)
                            cursor.execute('''
                                INSERT INTO scheduled_activations (id, user_id, plan_id, activation_date, expiry_date, created_at)
                                VALUES (?, ?, ?, ?, ?, ?)
                            ''', (str(uuid.uuid4()), current_user.id, ordered_plan.id, activation_date.isoformat(), expiry_date.isoformat(), created_at))
                            activation_messages.append(f"{ordered_plan.name} will activate on {activation_date.strftime('%Y-%m-%d')} after your current plan expires")
                            # Store activation period on order item
                            item_activation_start = activation_date.isoformat()
                            item_activation_end = expiry_date.isoformat()

                            # Send notification only if expiry_alerts is enabled (scheduled activation related to plan lifecycle)
                            if should_send_notification(cursor, current_user.id, 'expiry_alerts'):
                                sched_notif_id = str(uuid.uuid4())
                                cursor.execute('''
                                    INSERT INTO notifications (id, user_id, title, message, type, read_status)
                                    VALUES (?, ?, ?, ?, ?, 0)
                                ''', (
                                    sched_notif_id,
                                    current_user.id,
                                    'Scheduled Activation Created',
                                    f"{ordered_plan.name} will auto-activate from {activation_date.strftime('%Y-%m-%d')} to {expiry_date.strftime('%Y-%m-%d')}. No action needed.",
                                    'info'
                                ))
                        else:
                            # No active plan or already expired -> activate now
                            expiry_date = (now_dt + timedelta(days=ordered_plan.validity_days)).isoformat()
                            cursor.execute('''
                                UPDATE users 
                                SET plan_id = ?, plan_expiry_date = ?, data_total_gb = ?, data_used_gb = 0
                                WHERE id = ?
                            ''', (ordered_plan.id, expiry_date, ordered_plan.data_gb, current_user.id))
                            plan_activated = True
                            activated_plan_name = ordered_plan.name
                            activation_messages.append(f"{ordered_plan.name} activated immediately")
                            # Activation period for immediate activation
                            item_activation_start = now_dt.isoformat()
                            item_activation_end = expiry_date

                            # Send notification only if expiry_alerts is enabled (plan activation related to plan lifecycle)
                            if should_send_notification(cursor, current_user.id, 'expiry_alerts'):
                                act_notif_id = str(uuid.uuid4())
                                cursor.execute('''
                                    INSERT INTO notifications (id, user_id, title, message, type, read_status)
                                    VALUES (?, ?, ?, ?, ?, 0)
                                ''', (
                                    act_notif_id,
                                    current_user.id,
                                    'Plan Activated',
                                    f"{ordered_plan.name} is active from {now_dt.strftime('%Y-%m-%d')} to {datetime.fromisoformat(expiry_date).strftime('%Y-%m-%d')}",
                                    'success'
                                ))

                # Insert order item with activation period
                cursor.execute('''
                    INSERT INTO order_items (id, order_id, plan_id, addon_id, quantity, price, activation_start, activation_end)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (order_item_id, order_id, cart_item[1], cart_item[2], cart_item[3], cart_item[4], item_activation_start, item_activation_end))

            # Mock payment - no balance deduction
            # Keep account balance unchanged for display purposes

            # Clear cart
            cursor.execute('DELETE FROM cart_items WHERE user_id = ?', (current_user.id,))

            # Create order notification - always send as it's a transaction confirmation
            # (independent of alert preferences since it's a receipt/confirmation)
            notif_id = str(uuid.uuid4())
            summary = ", ".join(ordered_items) if ordered_items else "Plan Purchase"
            cursor.execute('''
                INSERT INTO notifications (id, user_id, title, message, type, read_status)
                VALUES (?, ?, ?, ?, ?, 0)
            ''', (notif_id, current_user.id, 'Order Successful', f"Your order {order_id} was completed successfully. Items: {summary}. Amount: ₹{total_amount} (Mock Payment)", 'success'))

            # Remove low balance notifications since we don't track balance
            # Delete any legacy low-balance notifications
            cursor.execute('''
                DELETE FROM notifications 
                WHERE user_id = ? AND title = 'Account Balance Low'
            ''', (current_user.id,))

            conn.commit()

        return {
            "message": "Order created successfully",
            "order_id": order_id,
            "total_amount": total_amount,
            "status": "completed",
            "created_at": created_at,
            "plan_activated": plan_activated,
            "activated_plan": activated_plan_name if plan_activated else None,
            "addons_activated": addons_activated,
            "activation_details": activation_messages,
            "payment_method": "mock"  # Indicate this is a mock payment
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f" Order creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error while creating order")

@app.get("/dashboard/summary")
async def get_dashboard_summary(current_user: User = Depends(get_current_user)):
    try:
        print(f" Getting dashboard summary for user: {current_user.id}")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Get recent orders
            cursor.execute('''
                SELECT id, total_amount, status, created_at
                FROM orders 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT 5
            ''', (current_user.id,))
            
            recent_orders = []
            total_spent = 0
            for row in cursor.fetchall():
                order_data = {
                    "id": row[0],
                    "total_amount": row[1],
                    "status": row[2],
                    "created_at": row[3]
                               }
                recent_orders.append(order_data)
                if row[2] in ['completed', 'active']:
                    total_spent += row[1]
            
            # Get cart count
            cursor.execute('SELECT COUNT(*) FROM cart_items WHERE user_id = ?', (current_user.id,))
            cart_count = cursor.fetchone()[0]
            
            # Get total orders count
            cursor.execute('SELECT COUNT(*) FROM orders WHERE user_id = ?', (current_user.id,))
            total_orders = cursor.fetchone()[0]
            
            # Find current plan details
            current_plan_details = None
            days_remaining = 0
            
            if current_user.plan_id:
                current_plan_details = next((p for p in PLANS if p.id == current_user.plan_id), None)
                
                # Calculate days remaining
                if current_user.plan_expiry_date:
                    days_remaining = max(0, (current_user.plan_expiry_date - datetime.now()).days)
                    print(f" Plan expiry: {current_user.plan_expiry_date}, Days remaining: {days_remaining}")
                
                # Add days_remaining to plan details
                if current_plan_details:
                    current_plan_details = {
                        "id": current_plan_details.id,
                        "name": current_plan_details.name,
                        "price": current_plan_details.price,
                        "data_gb": current_plan_details.data_gb,
                        "voice_minutes": current_plan_details.voice_minutes,
                        "sms_count": current_plan_details.sms_count,
                        "validity_days": current_plan_details.validity_days,
                        "description": current_plan_details.description
                    }
            
            # Get REAL usage data from database - NO SIMULATION
            cursor.execute('''
                SELECT data_used_gb, data_total_gb, voice_minutes, sms_count
                FROM users 
                WHERE id = ?
            ''', (current_user.id,))
            
            usage_row = cursor.fetchone()
            
            # Calculate USED amounts from REMAINING amounts
            # DB stores: data_used_gb (used), voice_minutes (remaining), sms_count (remaining)
            voice_remaining = int(usage_row[2]) if usage_row and usage_row[2] else 0
            sms_remaining = int(usage_row[3]) if usage_row and usage_row[3] else 0
            
            # Get total from plan
            voice_total = current_plan_details["voice_minutes"] if current_plan_details else voice_remaining
            sms_total = current_plan_details["sms_count"] if current_plan_details else sms_remaining
            
            # Calculate used = total - remaining
            voice_used = max(0, voice_total - voice_remaining)
            sms_used = max(0, sms_total - sms_remaining)
            
            usage_stats = {
                "data_used_gb": float(usage_row[0]) if usage_row and usage_row[0] else 0.0,
                "data_total_gb": float(usage_row[1]) if usage_row and usage_row[1] else (current_plan_details["data_gb"] if current_plan_details else 0.0),
                "voice_minutes_used": voice_used,
                "voice_minutes_total": voice_total,
                "sms_used": sms_used,
                "sms_total": sms_total
            }
            
            # Calculate percentages
            data_percentage = 0
            voice_percentage = 0
            sms_percentage = 0
            
            if usage_stats["data_total_gb"] > 0:
                data_percentage = min((usage_stats["data_used_gb"] / usage_stats["data_total_gb"]) * 100, 100)
            
            if usage_stats["voice_minutes_total"] > 0:
                voice_percentage = min((usage_stats["voice_minutes_used"] / usage_stats["voice_minutes_total"]) * 100, 100)
            
            if usage_stats["sms_total"] > 0:
                sms_percentage = min((usage_stats["sms_used"] / usage_stats["sms_total"]) * 100, 100)
            
            print(f"[USAGE] Data: {usage_stats['data_used_gb']:.2f}/{usage_stats['data_total_gb']}GB ({data_percentage:.1f}%), Voice: {usage_stats['voice_minutes_used']}/{usage_stats['voice_minutes_total']}min ({voice_percentage:.1f}%), SMS: {usage_stats['sms_used']}/{usage_stats['sms_total']} ({sms_percentage:.1f}%)")
            
            return {
                "user": {
                    "id": current_user.id,
                    "name": current_user.full_name,
                    "email": current_user.email,
                    "phone": current_user.phone
                },
                "current_plan": current_plan_details,
                "account_balance": current_user.account_balance,
                "usage_stats": usage_stats,
                "usage_percentages": {
                    "data": round(data_percentage, 1),
                    "voice": round(voice_percentage, 1),
                    "sms": round(sms_percentage, 1)
                },
                "recent_orders": recent_orders,
                "cart_items": cart_count,
                "total_orders": total_orders,
                "total_spent": total_spent,
                "plan_expiry": current_user.plan_expiry_date.isoformat() if current_user.plan_expiry_date else None,
                "days_remaining": days_remaining,
                "recommendations": PLANS[:3]  # Simple recommendations
            }
    
    except Exception as e:
        print(f" Dashboard summary error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error while loading dashboard")

@app.get("/notifications/")
async def get_notifications(current_user: User = Depends(get_current_user)):
    """Get user notifications with real-time usage-based alerts"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            # Fetch user notification preferences
            cursor.execute('SELECT notification_preferences FROM users WHERE id = ?', (current_user.id,))
            prefs_row = cursor.fetchone()
            
            # Parse notification preferences (default to all enabled)
            import json
            notification_prefs = {
                "usage_alerts": True,
                "expiry_alerts": True,
                "email": True,
                "sms": True,
                "push": True,
                "promotional": False
            }
            if prefs_row and prefs_row['notification_preferences']:
                try:
                    notification_prefs = json.loads(prefs_row['notification_preferences'])
                except:
                    pass

            # Fetch current balance and usage data
            cursor.execute('''
                SELECT account_balance, data_used_gb, data_total_gb, 
                       voice_minutes, sms_count, plan_id, plan_expiry_date
                FROM users WHERE id = ?
            ''', (current_user.id,))
            user_row = cursor.fetchone()
            
            if not user_row:
                raise HTTPException(status_code=404, detail="User not found")
            
            current_balance = user_row[0] or 0
            data_used = user_row[1] or 0
            data_total = user_row[2] or 0
            voice_remaining = user_row[3] or 0  # REMAINING
            sms_remaining = user_row[4] or 0    # REMAINING
            plan_id = user_row[5]
            plan_expiry = user_row[6]
            
            # Get plan totals
            voice_total = 0
            sms_total = 0
            if plan_id:
                plan = next((p for p in PLANS if p.id == plan_id), None)
                if plan:
                    voice_total = plan.voice_minutes
                    sms_total = plan.sms_count
            
            # Calculate used from remaining
            voice_used = max(0, voice_total - voice_remaining)
            sms_used = max(0, sms_total - sms_remaining)
            
            # Calculate percentages
            data_percent = (data_used / data_total * 100) if data_total > 0 else 0
            voice_percent = (voice_used / voice_total * 100) if voice_total > 0 else 0
            sms_percent = (sms_used / sms_total * 100) if sms_total > 0 else 0
            
            LOW_BALANCE_THRESHOLD = 300

            # Get stored notifications
            cursor.execute('''
                SELECT id, title, message, type, read_status, created_at
                FROM notifications 
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (current_user.id,))

            stored_notifications = []
            read_notification_ids = set()
            for row in cursor.fetchall():
                # Skip outdated low-balance notifications if balance is fine now
                if row['title'] == 'Account Balance Low' and current_balance >= LOW_BALANCE_THRESHOLD:
                    continue
                
                notification_type = row['type']
                
                # Only filter promotional notifications (these are spam-like)
                if notification_type == 'promotion' and not notification_prefs.get("promotional", False):
                    continue
                
                # Show all other stored notifications regardless of preferences
                # (They were already created, so they should remain visible)
                stored_notifications.append({
                    "id": row['id'],
                    "title": row['title'],
                    "message": row['message'],
                    "type": row['type'],
                    "read": bool(row['read_status']),
                    "created_at": row['created_at']
                })
                if row['read_status']:
                    read_notification_ids.add(row['id'])

            # Dynamic real-time notifications
            notifications = []

            # Plan expiry alert (only if expiry_alerts is enabled)
            if notification_prefs.get("expiry_alerts", True) and plan_expiry and "expiry_alert" not in read_notification_ids:
                try:
                    expiry_dt = datetime.fromisoformat(plan_expiry.replace('Z', '+00:00'))
                    days_until_expiry = (expiry_dt - datetime.now()).days
                    if days_until_expiry <= 7:
                        severity = "critical" if days_until_expiry <= 3 else "warning"
                        notifications.append({
                            "id": "expiry_alert",
                            "title": "Plan Expiring Soon" if days_until_expiry > 3 else "Plan Expires Very Soon!",
                            "message": f"Your plan expires in {days_until_expiry} day{'s' if days_until_expiry != 1 else ''}. Renew now to avoid service interruption.",
                            "type": severity,
                            "read": False,
                            "created_at": datetime.now().isoformat(),
                            "action": "renew_plan"
                        })
                except:
                    pass

            # Data usage alert (real-time) - only if usage_alerts is enabled
            if notification_prefs.get("usage_alerts", True) and "data_alert" not in read_notification_ids and data_total > 0:
                if data_percent >= 90:
                    notifications.append({
                        "id": "data_alert",
                        "title": "Critical: Data Limit Reached",
                        "message": f"You've used {data_percent:.1f}% ({data_used:.2f}GB of {data_total}GB) of your data! Consider upgrading.",
                        "type": "critical",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "upgrade_plan"
                    })
                elif data_percent >= 75:
                    notifications.append({
                        "id": "data_alert",
                        "title": "High Data Usage",
                        "message": f"You've used {data_percent:.1f}% of your data allowance.",
                        "type": "warning",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "view_usage"
                    })
            
            # Voice usage alert (real-time) - only if usage_alerts is enabled
            if notification_prefs.get("usage_alerts", True) and "voice_alert" not in read_notification_ids and voice_total > 0:
                if voice_percent >= 90:
                    notifications.append({
                        "id": "voice_alert",
                        "title": "Critical: Voice Minutes Low",
                        "message": f"Only {voice_remaining} minutes remaining out of {voice_total} minutes! Consider adding a voice booster.",
                        "type": "critical",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "add_addon"
                    })
                elif voice_percent >= 75:
                    notifications.append({
                        "id": "voice_alert",
                        "title": "Voice Minutes Running Low",
                        "message": f"You've used {voice_percent:.1f}% ({voice_used} of {voice_total} minutes).",
                        "type": "warning",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "view_usage"
                    })
            
            # SMS usage alert (real-time) - only if usage_alerts is enabled
            if notification_prefs.get("usage_alerts", True) and "sms_alert" not in read_notification_ids and sms_total > 0:
                if sms_percent >= 90:
                    notifications.append({
                        "id": "sms_alert",
                        "title": "Critical: SMS Limit Reached",
                        "message": f"Only {sms_remaining} SMS remaining out of {sms_total}! Add an SMS pack to continue.",
                        "type": "critical",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "add_addon"
                    })
                elif sms_percent >= 75:
                    notifications.append({
                        "id": "sms_alert",
                        "title": "SMS Usage High",
                        "message": f"You've used {sms_percent:.1f}% ({sms_used} of {sms_total} SMS).",
                        "type": "warning",
                        "read": False,
                        "created_at": datetime.now().isoformat(),
                        "action": "view_usage"
                    })
            
            # Remove low balance alert - we don't track balances anymore
            # Keep notifications list as is without balance checks

            # Combine stored and dynamic notifications
            return stored_notifications + notifications

    except Exception as e:
        print(f" Notifications error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to fetch notifications")

@app.post("/notifications/{notification_id}/mark-read")
async def mark_notification_read(notification_id: str, current_user: User = Depends(get_current_user)):
    """Mark a notification as read. If it's a dynamic notification, store a read record."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            # Try to update an existing stored notification
            cursor.execute('''
                UPDATE notifications 
                SET read_status = 1
                WHERE id = ? AND user_id = ?
            ''', (notification_id, current_user.id))

            rows_updated = cursor.rowcount

            # If not found, handle dynamic notifications by inserting a read record
            if rows_updated == 0 and notification_id in ["expiry_alert", "data_alert", "voice_alert", "sms_alert", "balance_alert", "promo_alert"]:
                title_map = {
                    "expiry_alert": "Plan Expiring Soon",
                    "data_alert": "High Data Usage",
                    "voice_alert": "Voice Minutes Alert",
                    "sms_alert": "SMS Usage Alert",
                    "balance_alert": "Low Balance Alert",
                    "promo_alert": "Promotion"
                }
                message_map = {
                    "expiry_alert": "Dynamic system notification: expiry alert marked as read.",
                    "data_alert": "Dynamic system notification: data usage alert marked as read.",
                    "voice_alert": "Dynamic system notification: voice usage alert marked as read.",
                    "sms_alert": "Dynamic system notification: SMS usage alert marked as read.",
                    "balance_alert": "Dynamic system notification: balance alert marked as read.",
                    "promo_alert": "Dynamic system notification: promo alert marked as read."
                }
                cursor.execute('''
                    INSERT INTO notifications (id, user_id, title, message, type, read_status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    notification_id,
                    current_user.id,
                    title_map.get(notification_id, f"System Alert - {notification_id}"),
                    message_map.get(notification_id, "Dynamic system notification"),
                    "info",
                    1,
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ))
                rows_updated = 1

            conn.commit()

        return {"message": "Notification marked as read", "notification_id": notification_id, "updated": bool(rows_updated)}

    except Exception as e:
        print(f" Mark notification read error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to mark notification as read: {str(e)}")

@app.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get user profile information"""
    # Fetch notification preferences from database
    import json
    notification_prefs = {
        "usage_alerts": True,
        "expiry_alerts": True,
        "email": True,
        "sms": True,
        "push": True,
        "promotional": False
    }
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT notification_preferences FROM users WHERE id = ?', (current_user.id,))
            row = cursor.fetchone()
            if row and row['notification_preferences']:
                notification_prefs = json.loads(row['notification_preferences'])
    except Exception as e:
        print(f"⚠️ Error loading notification preferences: {e}")
    
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone": current_user.phone,
        "address": current_user.address,
        "plan_id": current_user.plan_id,
        "account_balance": current_user.account_balance,
        "current_usage": current_user.current_usage,
        "plan_expiry_date": current_user.plan_expiry_date.isoformat() if current_user.plan_expiry_date else None,
        "notification_preferences": notification_prefs
    }

@app.put("/profile")
async def update_profile(profile_data: dict, current_user: User = Depends(get_current_user)):
    """Update user profile information"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Update user profile
            cursor.execute('''
                UPDATE users 
                SET full_name = ?, phone = ?, address = ?
                WHERE id = ?
            ''', (
                profile_data.get("full_name", current_user.full_name),
                profile_data.get("phone", current_user.phone),
                profile_data.get("address", current_user.address),
                current_user.id
            ))
            
            conn.commit()
            
            return {"message": "Profile updated successfully"}
    
    except Exception as e:
        print(f" Profile update error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update profile")

@app.put("/profile/change-password")
async def change_password(password_data: dict, current_user: User = Depends(get_current_user)):
    """Change user password"""
    try:
        current_password = password_data.get("current_password")
        new_password = password_data.get("new_password")
        
        if not current_password or not new_password:
            raise HTTPException(status_code=400, detail="Current and new passwords are required")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Verify current password
            cursor.execute("SELECT password_hash FROM users WHERE id = ?", (current_user.id,))
            row = cursor.fetchone()
            
            if not row:
                raise HTTPException(status_code=404, detail="User not found")
            
            # Check if current password matches (hash comparison)
            current_hash = hashlib.md5(current_password.encode()).hexdigest()
            if row[0] != current_hash:
                raise HTTPException(status_code=401, detail="Current password is incorrect")
            
            # Update to new password
            new_hash = hashlib.md5(new_password.encode()).hexdigest()
            cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, current_user.id))
            conn.commit()
            
            return {"message": "Password changed successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Password change error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to change password")

@app.get("/profile/payment-methods")
async def get_payment_methods(current_user: User = Depends(get_current_user)):
    """Get user's payment methods"""
    try:
        # Mock payment methods data for demo
        payment_methods = [
            {
                "id": "pm_1",
                "type": "credit_card",
                "details": "**** **** **** 4242",
                "is_default": True
            },
            {
                "id": "pm_2",
                "type": "debit_card",
                "details": "**** **** **** 5555",
                "is_default": False
            }
        ]
        
        return {"payment_methods": payment_methods}
    
    except Exception as e:
        print(f" Get payment methods error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch payment methods")

@app.post("/profile/payment-methods")
async def add_payment_method(payment_data: dict, current_user: User = Depends(get_current_user)):
    """Add a new payment method"""
    try:
        # Mock adding payment method
        payment_info = {
            "id": f"pm_{random.randint(100, 999)}",
            "type": payment_data.get("type", "credit_card"),
            "details": payment_data.get("details", "****"),
            "is_default": payment_data.get("is_default", False)
        }
        
        return {"message": "Payment method added successfully", "payment_method": payment_info}
    
    except Exception as e:
        print(f" Add payment method error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to add payment method")

@app.delete("/profile/payment-methods/{payment_id}")
async def delete_payment_method(payment_id: str, current_user: User = Depends(get_current_user)):
    """Delete a payment method"""
    try:
        # Mock deletion
        return {"message": "Payment method deleted successfully"}
    
    except Exception as e:
        print(f" Delete payment method error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete payment method")

@app.get("/profile/usage-history")
async def get_usage_history(current_user: User = Depends(get_current_user)):
    """Get user's usage history"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check if usage_history table exists
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='usage_history'
            """)
            
            if not cursor.fetchone():
                # Return mock data if table doesn't exist
                history = [
                    {
                        "date": "2025-10-25",
                        "data_used_gb": 2.5,
                        "voice_used_minutes": 120,
                        "sms_used": 45
                    },
                    {
                        "date": "2025-10-20",
                        "data_used_gb": 3.2,
                        "voice_used_minutes": 95,
                        "sms_used": 32
                    },
                    {
                        "date": "2025-10-15",
                        "data_used_gb": 1.8,
                        "voice_used_minutes": 150,
                        "sms_used": 28
                    }
                ]
            else:
                # Fetch from database
                cursor.execute("""
                    SELECT date, data_used_gb, voice_used_minutes, sms_used 
                    FROM usage_history 
                    WHERE user_id = ? 
                    ORDER BY date DESC 
                    LIMIT 30
                """, (current_user.id,))
                
                rows = cursor.fetchall()
                history = [
                    {
                        "date": row[0],
                        "data_used_gb": row[1],
                        "voice_used_minutes": row[2],
                        "sms_used": row[3]
                    }
                    for row in rows
                ]
        
        return {"history": history}
    
    except Exception as e:
        print(f" Get usage history error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to fetch usage history")

@app.put("/profile/notification-preferences")
async def update_notification_preferences(preferences: dict, current_user: User = Depends(get_current_user)):
    """Update user's notification preferences"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Convert preferences dict to JSON string
            import json
            preferences_json = json.dumps(preferences)
            
            # Update notification preferences in users table
            cursor.execute("""
                UPDATE users 
                SET notification_preferences = ?
                WHERE id = ?
            """, (preferences_json, current_user.id))
            
            conn.commit()
            
            return {"message": "Notification preferences updated successfully", "preferences": preferences}
    
    except Exception as e:
        print(f"❌ Update notification preferences error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to update notification preferences")


# ============================================
# AUTO-RENEWAL MANAGEMENT ENDPOINTS
# ============================================

@app.get("/profile/auto-renewal")
async def get_auto_renewal_status(current_user: User = Depends(get_current_user)):
    """Get user's auto-renewal settings"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT auto_renew, auto_renew_plan_id, preferred_payment_method
                FROM users 
                WHERE id = ?
            ''', (current_user.id,))
            
            row = cursor.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="User not found")
            
            auto_renew = bool(row[0])
            auto_renew_plan_id = row[1]
            payment_method = row[2]
            
            # Get plan details if auto_renew_plan_id exists
            plan_details = None
            if auto_renew_plan_id:
                plan = next((p for p in PLANS if p.id == auto_renew_plan_id), None)
                if plan:
                    plan_details = {
                        "id": plan.id,
                        "name": plan.name,
                        "price": plan.price,
                        "validity_days": plan.validity_days
                    }
            
            return {
                "auto_renew_enabled": auto_renew,
                "auto_renew_plan": plan_details,
                "payment_method": payment_method
            }
    
    except Exception as e:
        print(f"❌ Get auto-renewal status error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch auto-renewal status")


@app.post("/profile/auto-renewal")
async def update_auto_renewal(request: dict, current_user: User = Depends(get_current_user)):
    """Enable or disable auto-renewal"""
    try:
        enabled = request.get("enabled", False)
        plan_id = request.get("plan_id")  # Optional: specific plan to auto-renew
        payment_method = request.get("payment_method", "account_balance")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            if enabled:
                # Validate plan_id if provided
                if plan_id:
                    plan = next((p for p in PLANS if p.id == plan_id), None)
                    if not plan:
                        raise HTTPException(status_code=404, detail="Plan not found")
                
                cursor.execute('''
                    UPDATE users 
                    SET auto_renew = 1, 
                        auto_renew_plan_id = ?,
                        preferred_payment_method = ?
                    WHERE id = ?
                ''', (plan_id, payment_method, current_user.id))
                
                message = "Auto-renewal enabled successfully"
            else:
                cursor.execute('''
                    UPDATE users 
                    SET auto_renew = 0,
                        auto_renew_plan_id = NULL
                    WHERE id = ?
                ''', (current_user.id,))
                
                message = "Auto-renewal disabled successfully"
            
            conn.commit()
            
            print(f"✅ Auto-renewal {'enabled' if enabled else 'disabled'} for user {current_user.id}")
            
            return {"message": message, "auto_renew_enabled": enabled}
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Update auto-renewal error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update auto-renewal settings")


@app.get("/usage/alerts")
async def get_usage_alerts(current_user: User = Depends(get_current_user)):
    """Get usage alerts and thresholds for the current user - with real-time usage calculation"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Get current user usage
            # Note: voice_minutes and sms_count store REMAINING values, not used
            cursor.execute("""
                SELECT data_used_gb, data_total_gb, voice_minutes, sms_count, plan_id
                FROM users 
                WHERE id = ?
            """, (current_user.id,))
            
            row = cursor.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="User not found")
            
            data_used = row[0] or 0
            data_total = row[1] or 0
            voice_remaining = row[2] or 0  # This is REMAINING
            sms_remaining = row[3] or 0    # This is REMAINING
            plan_id = row[4]
            
            # Get plan totals for voice and SMS
            voice_total = 0
            sms_total = 0
            if plan_id:
                plan = next((p for p in PLANS if p.id == plan_id), None)
                if plan:
                    voice_total = plan.voice_minutes
                    sms_total = plan.sms_count
            
            # Calculate USED values from remaining
            voice_used = max(0, voice_total - voice_remaining)
            sms_used = max(0, sms_total - sms_remaining)
            
            # Calculate usage percentages
            data_percent = (data_used / data_total * 100) if data_total > 0 else 0
            voice_percent = (voice_used / voice_total * 100) if voice_total > 0 else 0
            sms_percent = (sms_used / sms_total * 100) if sms_total > 0 else 0
            
            # Generate alerts based on usage
            alerts = []
            
            # Data alerts
            if data_percent >= 90:
                alerts.append({
                    "id": "alert_data_critical",
                    "type": "data",
                    "severity": "critical",
                    "message": f"Critical: You've used {data_percent:.1f}% of your data!",
                    "usage_percent": data_percent,
                    "remaining": data_total - data_used
                })
            elif data_percent >= 75:
                alerts.append({
                    "id": "alert_data_warning",
                    "type": "data",
                    "severity": "warning",
                    "message": f"Warning: You've used {data_percent:.1f}% of your data.",
                    "usage_percent": data_percent,
                    "remaining": data_total - data_used
                })
            elif data_percent >= 50:
                alerts.append({
                    "id": "alert_data_info",
                    "type": "data",
                    "severity": "info",
                    "message": f"You've used {data_percent:.1f}% of your data.",
                    "usage_percent": data_percent,
                    "remaining": data_total - data_used
                })
            
            # Voice alerts
            if voice_percent >= 90:
                alerts.append({
                    "id": "alert_voice_critical",
                    "type": "voice",
                    "severity": "critical",
                    "message": f"Critical: You've used {voice_percent:.1f}% of your voice minutes!",
                    "usage_percent": voice_percent,
                    "remaining": voice_total - voice_used
                })
            elif voice_percent >= 75:
                alerts.append({
                    "id": "alert_voice_warning",
                    "type": "voice",
                    "severity": "warning",
                    "message": f"Warning: You've used {voice_percent:.1f}% of your voice minutes.",
                    "usage_percent": voice_percent,
                    "remaining": voice_total - voice_used
                })
            
            # SMS alerts
            if sms_percent >= 90:
                alerts.append({
                    "id": "alert_sms_critical",
                    "type": "sms",
                    "severity": "critical",
                    "message": f"Critical: You've used {sms_percent:.1f}% of your SMS!",
                    "usage_percent": sms_percent,
                    "remaining": sms_total - sms_used
                })
            elif sms_percent >= 75:
                alerts.append({
                    "id": "alert_sms_warning",
                    "type": "sms",
                    "severity": "warning",
                    "message": f"Warning: You've used {sms_percent:.1f}% of your SMS.",
                    "usage_percent": sms_percent,
                    "remaining": sms_total - sms_used
                })
            
            # Usage summary
            usage_summary = {
                "data": {
                    "used": data_used,
                    "total": data_total,
                    "percent": data_percent,
                    "remaining": data_total - data_used
                },
                "voice": {
                    "used": voice_used,
                    "total": voice_total,
                    "percent": voice_percent,
                    "remaining": voice_total - voice_used
                },
                "sms": {
                    "used": sms_used,
                    "total": sms_total,
                    "percent": sms_percent,
                    "remaining": sms_total - sms_used
                }
            }
            
            return {
                "alerts": alerts,
                "usage": usage_summary,
                "thresholds": {
                    "warning": 75,
                    "critical": 90
                }
            }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f" Get usage alerts error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to fetch usage alerts")

@app.get("/scheduled-activations")
async def get_scheduled_activations(current_user: User = Depends(get_current_user)):
    """Get scheduled plan activations from scheduled_activations table"""
    try:
        print(f" Getting scheduled activations for user: {current_user.id}")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Get actual scheduled activations from the database
            # Status can be 'pending' or 'scheduled'
            cursor.execute('''
                SELECT id, plan_id, activation_date, expiry_date, status, created_at
                FROM scheduled_activations
                WHERE user_id = ? AND status IN ('pending', 'scheduled')
                ORDER BY activation_date ASC
            ''', (current_user.id,))
            
            scheduled_activations = []
            for row in cursor.fetchall():
                sched_id, plan_id, activation_date, expiry_date, status, created_at = row
                
                item_name = "Unknown Plan"
                item_type = "plan"
                
                # Get plan details
                plan = next((p for p in PLANS if p.id == plan_id), None)
                if plan:
                    item_name = plan.name
                    item_type = plan.category if hasattr(plan, 'category') else "plan"
                    plan_details = {
                        "name": plan.name,
                        "price": plan.price,
                        "data_gb": plan.data_gb,
                        "voice_minutes": plan.voice_minutes,
                        "sms_count": plan.sms_count,
                        "validity_days": plan.validity_days,
                        "category": item_type
                    }
                else:
                    plan_details = None
                
                scheduled_activations.append({
                    "id": sched_id,
                    "item_name": item_name,
                    "item_type": item_type,
                    "plan": plan_details,  # Full plan object for frontend
                    "activation_date": activation_date,
                    "scheduled_date": activation_date,  # Alias for compatibility
                    "expiry_date": expiry_date,
                    "status": status,
                    "created_at": created_at
                })
            
            print(f" Found {len(scheduled_activations)} scheduled activations")
            
            return {
                "scheduled_activations": scheduled_activations,
                "count": len(scheduled_activations)
            }
    
    except Exception as e:
        print(f" Scheduled activations error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch scheduled activations: {str(e)}")


# ============================================
# USAGE SIMULATION ENDPOINTS
# ============================================

@app.post("/simulate-usage")
async def trigger_usage_simulation(current_user: User = Depends(get_current_user)):
    """
    Manually trigger usage simulation for the current user
    Simulates realistic data, voice, and SMS usage
    """
    try:
        print(f"📱 Manual usage simulation triggered by user: {current_user.id}")
        
        # Trigger simulation for current user only
        result = await usage_simulator.simulate_once(user_id=current_user.id)
        
        if result["success"]:
            print(f"✅ Simulation successful: {result['message']}")
            return {
                "success": True,
                "message": result["message"],
                "intensity": result["intensity"],
                "time_of_day": result["time_of_day"],
                "details": result["details"][0] if result["details"] else None
            }
        else:
            print(f"⚠️ Simulation failed: {result['message']}")
            raise HTTPException(status_code=400, detail=result["message"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error triggering simulation: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to simulate usage: {str(e)}")


@app.post("/simulate-usage/all")
async def trigger_all_users_simulation(current_user: User = Depends(get_current_user)):
    """
    Manually trigger usage simulation for all active users (admin feature)
    """
    try:
        print(f"📱 Bulk usage simulation triggered by user: {current_user.id}")
        
        # Trigger simulation for all active users
        result = await usage_simulator.simulate_once()
        
        if result["success"]:
            print(f"✅ Bulk simulation successful: {result['message']}")
            return {
                "success": True,
                "message": result["message"],
                "users_updated": result["users_updated"],
                "intensity": result["intensity"],
                "time_of_day": result["time_of_day"]
            }
        else:
            print(f"⚠️ Bulk simulation failed: {result['message']}")
            raise HTTPException(status_code=400, detail=result["message"])
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error triggering bulk simulation: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to simulate usage: {str(e)}")


# ==================== AI ENDPOINTS ====================

@app.post("/ai/query")
async def ai_query(request: dict, current_user: User = Depends(get_current_user)):
    """Handle natural language queries about plans"""
    try:
        query = request.get("query", "").lower()
        user_id = current_user.id
        
        # Get user's current usage data
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Try to get user data, with fallback defaults
            try:
                cursor.execute("""
                    SELECT data_used_gb, data_total_gb, voice_minutes, sms_count, plan_id
                    FROM users WHERE id = ?
                """, (user_id,))
                user = cursor.fetchone()
            except Exception as db_error:
                print(f"Database query error: {db_error}")
                user = None
            
            response_text = ""
            relevant_plans = []
            follow_up_questions = []
            
            # Analyze query intent and provide intelligent responses
            if any(word in query for word in ["recommend", "suggest", "best plan", "which plan", "plan for me"]):
                # Get user usage with safe defaults
                data_used = user[0] if user and user[0] else 5
                data_total = user[1] if user and user[1] else 10
                usage_percent = (data_used / data_total * 100) if data_total > 0 else 50
                
                if "budget" in query or "cheap" in query or "₹" in query:
                    # Extract budget if mentioned
                    budget = 500
                    if "₹" in query:
                        numbers = re.findall(r'₹?(\d+)', query)
                        if numbers:
                            budget = int(numbers[0])
                    
                    cursor.execute("""
                        SELECT id, name, price, data_gb, voice_minutes, sms_count
                        FROM plans WHERE price <= ? AND is_active = 1 AND category != 'addon'
                        ORDER BY price ASC LIMIT 3
                    """, (budget,))
                    
                    response_text = f"Based on your budget of ₹{budget}, here are my top recommendations:\n\n"
                    for row in cursor.fetchall():
                        relevant_plans.append({
                            "id": row[0], "name": row[1], "price": row[2],
                            "data_gb": row[3], "voice_minutes": row[4], "sms_count": row[5]
                        })
                        response_text += f"📱 **{row[1]}** - ₹{row[2]}/month\n"
                        response_text += f"   • {row[3]}GB Data, {row[4]} mins Voice, {row[5]} SMS\n\n"
                    
                    response_text += f"These plans offer great value within your budget!"
                    follow_up_questions = [
                        "Tell me more about the first plan",
                        "Do you have plans with more data?",
                        "Show me family plans"
                    ]
                else:
                    # General recommendation based on usage
                    if usage_percent > 80:
                        response_text = f"I see you're using {usage_percent:.0f}% of your data! You're a heavy user. Let me suggest plans with more data:\n\n"
                        cursor.execute("""
                            SELECT id, name, price, data_gb, voice_minutes, sms_count
                            FROM plans WHERE data_gb > ? AND is_active = 1 AND category != 'addon'
                            ORDER BY data_gb DESC LIMIT 3
                        """, (data_total,))
                    else:
                        response_text = f"Based on your moderate usage ({usage_percent:.0f}% of data used), here are balanced plans perfect for you:\n\n"
                        cursor.execute("""
                            SELECT id, name, price, data_gb, voice_minutes, sms_count
                            FROM plans WHERE is_active = 1 AND category != 'addon'
                            ORDER BY price ASC LIMIT 3
                        """)
                    
                    for row in cursor.fetchall():
                        relevant_plans.append({
                            "id": row[0], "name": row[1], "price": row[2],
                            "data_gb": row[3], "voice_minutes": row[4], "sms_count": row[5]
                        })
                        response_text += f"📱 **{row[1]}** - ₹{row[2]}/month\n"
                        response_text += f"   • {row[3]}GB Data, {row[4]} mins Voice, {row[5]} SMS\n\n"
                    
                    follow_up_questions = [
                        f"Show me plans under ₹500",
                        "What about unlimited plans?",
                        "Compare these plans"
                    ]
            
            elif any(word in query for word in ["usage", "current plan", "how much", "data left", "balance"]):
                # Usage inquiry
                if user:
                    data_used = user[0] or 0
                    data_total = user[1] or 10
                    voice_left = user[2] or 0
                    sms_left = user[3] or 0
                    data_left = max(0, data_total - data_used)
                    usage_percent = (data_used / data_total * 100) if data_total > 0 else 0
                    
                    response_text = f"📊 **Your Current Usage Summary:**\n\n"
                    response_text += f"**Data:** {data_used:.1f}GB used out of {data_total}GB ({usage_percent:.1f}%)\n"
                    response_text += f"   • {data_left:.1f}GB remaining\n\n"
                    response_text += f"**Voice:** {voice_left} minutes left\n"
                    response_text += f"**SMS:** {sms_left} messages left\n\n"
                    
                    if usage_percent > 80:
                        response_text += "⚠️ **Alert:** You're running low on data! Consider upgrading your plan."
                        follow_up_questions = [
                            "Suggest plans with more data",
                            "How can I reduce data usage?",
                            "Show me data booster packs"
                        ]
                    elif usage_percent < 30:
                        response_text += "✅ **Great news:** You have plenty of resources left! You might save money with a smaller plan next time."
                        follow_up_questions = [
                            "Show me cheaper plans",
                            "When does my plan expire?",
                            "Analyze my usage patterns"
                        ]
                    else:
                        response_text += "✅ Your usage is well-balanced with your plan."
                        follow_up_questions = [
                            "Show me similar plans",
                            "What's the best plan for me?",
                            "Check my billing history"
                        ]
                else:
                    response_text = "I don't have your usage data yet. Please make sure you're logged in and have an active plan."
            
            elif any(word in query for word in ["roaming", "international", "travel", "abroad"]):
                # Roaming inquiry
                response_text = "🌍 **International Roaming Options:**\n\n"
                
                cursor.execute("""
                    SELECT id, name, price, description
                    FROM plans WHERE category = 'addon' AND (name LIKE '%roam%' OR name LIKE '%international%')
                    ORDER BY price ASC LIMIT 5
                """)
                roaming_packs = cursor.fetchall()
                
                if roaming_packs:
                    for row in roaming_packs:
                        response_text += f"✈️ **{row[1]}** - ₹{row[2]}\n"
                        response_text += f"   {row[3] or 'International roaming pack'}\n\n"
                    follow_up_questions = [
                        "Which countries are covered?",
                        "How do I activate roaming?",
                        "Show me data-only roaming packs"
                    ]
                else:
                    response_text += "We have roaming packs available for various countries. Popular destinations include:\n"
                    response_text += "• Singapore - Starting from ₹599\n"
                    response_text += "• USA - Starting from ₹1299\n"
                    response_text += "• Europe - Starting from ₹999\n\n"
                    response_text += "Would you like me to show detailed plans for a specific country?"
                    follow_up_questions = [
                        "Show Singapore roaming packs",
                        "Show USA roaming packs",
                        "Show Europe roaming packs"
                    ]
            
            elif any(word in query for word in ["bill", "billing", "payment", "charge", "invoice"]):
                # Billing inquiry
                if "increase" in query or "high" in query or "why" in query:
                    response_text = "💰 **Understanding Your Bill Increase:**\n\n"
                    response_text += "Your bill may have increased due to:\n"
                    response_text += "• Additional data usage charges (₹10/GB after limit)\n"
                    response_text += "• Roaming or STD call charges\n"
                    response_text += "• Add-on packs purchased\n"
                    response_text += "• Plan upgrade or renewal\n\n"
                    response_text += "Would you like me to check your detailed bill breakdown?"
                    follow_up_questions = [
                        "Show my billing history",
                        "Check for extra charges",
                        "How can I reduce my bill?"
                    ]
                else:
                    response_text = "💳 **Billing Information:**\n\n"
                    response_text += "I can help you with:\n"
                    response_text += "• View current bill status\n"
                    response_text += "• Check payment history\n"
                    response_text += "• Understand bill charges\n"
                    response_text += "• Set up auto-pay\n\n"
                    response_text += "What would you like to know?"
                    follow_up_questions = [
                        "Show my current bill",
                        "Check payment due date",
                        "Explain my last bill"
                    ]
            
            elif any(word in query for word in ["hi", "hello", "hey", "help"]):
                # Greeting
                response_text = "👋 Hello! I'm your AI telecom assistant. I can help you with:\n\n"
                response_text += "📱 **Plan Recommendations** - Find the perfect plan for your needs\n"
                response_text += "📊 **Usage Tracking** - Check your data, voice, and SMS balance\n"
                response_text += "🌍 **Roaming Assistance** - International and domestic roaming packs\n"
                response_text += "💰 **Billing Support** - Understand your bills and payments\n"
                response_text += "🎯 **Smart Suggestions** - Personalized plan upgrades\n\n"
                response_text += "How can I assist you today?"
                follow_up_questions = [
                    "Suggest me a plan based on my usage",
                    "Check my current usage",
                    "Show me roaming options"
                ]
            
            else:
                # Default fallback
                response_text = f"I understand you're asking about: {query}\n\n"
                response_text += "I can help you with:\n"
                response_text += "• Finding and recommending plans\n"
                response_text += "• Checking your usage and balance\n"
                response_text += "• Roaming and international packs\n"
                response_text += "• Billing and payment queries\n\n"
                response_text += "Could you please be more specific about what you need?"
                follow_up_questions = [
                    "Recommend me a plan",
                    "Check my usage",
                    "Show roaming options"
                ]
        
        return {
            "response": response_text,
            "reply": response_text,  # Support both field names
            "relevant_plans": relevant_plans,
            "follow_up_questions": follow_up_questions
        }
    except Exception as e:
        print(f"Error in AI query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ai/recommendations")
async def ai_recommendations(request: dict, current_user: dict = Depends(get_current_user)):
    """Get AI-powered plan recommendations"""
    try:
        preferences = request.get("preferences", {})
        max_budget = preferences.get("max_budget", 1000)
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, price, data_gb, voice_minutes, sms_count, 
                       validity_days, description, category
                FROM plans 
                WHERE category != 'addon' AND is_active = 1 AND price <= ?
                ORDER BY price ASC
                LIMIT 5
            """, (max_budget,))
            
            recommendations = []
            for row in cursor.fetchall():
                recommendations.append({
                    "plan_id": row[0],
                    "plan_name": row[1],
                    "price": row[2],
                    "data_gb": row[3],
                    "voice_minutes": row[4],
                    "sms_count": row[5],
                    "validity_days": row[6],
                    "description": row[7],
                    "category": row[8],
                    "confidence_score": 0.85,
                    "reasoning": f"This plan fits your budget of ₹{max_budget} and offers great value.",
                    "estimated_savings": 100
                })
        
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ai/usage-insights")
async def ai_usage_insights(current_user: dict = Depends(get_current_user)):
    """Get AI insights about usage patterns"""
    try:
        user_id = current_user.get("user_id")
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT data_used_gb, data_total_gb, voice_minutes, sms_count
                FROM users WHERE id = ?
            """, (user_id,))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            
            data_used = user[0] or 0
            data_total = user[1] or 10
            voice_remaining = user[2] or 500
            sms_remaining = user[3] or 100
            
            insights = []
            predictions = []
            
            # Data insight
            data_percent = (data_used / data_total * 100) if data_total > 0 else 0
            if data_percent > 80:
                insights.append({
                    "message": f"You've used {data_percent:.1f}% of your data. Consider upgrading!",
                    "priority": "high",
                    "category": "data",
                    "action_suggestion": "Upgrade to a higher data plan"
                })
            
            # Voice insight
            if voice_remaining < 100:
                insights.append({
                    "message": f"Only {voice_remaining} minutes of voice left.",
                    "priority": "medium",
                    "category": "voice",
                    "action_suggestion": "Add a voice booster pack"
                })
            
            # Predictions
            predictions.append({
                "resource_type": "data",
                "predicted_usage": f"{data_used + 2:.1f} GB",
                "unit": "GB",
                "usage_percentage": min(data_percent + 20, 100),
                "will_exceed": data_percent > 80,
                "predicted_overage": "2 GB" if data_percent > 80 else None,
                "recommendation": "Consider upgrading your data plan" if data_percent > 80 else "Usage is normal"
            })
        
        return {
            "insights": insights,
            "predictions": predictions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# HELPER FUNCTIONS FOR NOTIFICATIONS
# ============================================

def should_send_notification(cursor, user_id, notification_category):
    """
    Check if a notification should be sent based on user preferences.
    
    Args:
        cursor: Database cursor
        user_id: User ID
        notification_category: Category of notification ('expiry_alerts', 'usage_alerts', 'promotional', etc.)
    
    Returns:
        bool: True if notification should be sent, False otherwise
    """
    try:
        cursor.execute('SELECT notification_preferences FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        
        if not row or not row['notification_preferences']:
            # Default to allowing all notifications if no preferences set
            return True
        
        import json
        prefs = json.loads(row['notification_preferences'])
        
        # Return the preference for the given category (default to True if not found)
        return prefs.get(notification_category, True)
    
    except Exception as e:
        print(f"⚠️ Error checking notification preferences: {str(e)}")
        # On error, default to allowing notifications
        return True


# ============================================
# AUTO-RENEWAL BACKGROUND WORKER
# ============================================

class AutoRenewalWorker:
    """Background worker to handle automatic plan renewals"""
    
    def __init__(self):
        self.running = False
        self.thread = None
        self.check_interval = 60  # Check every 1 minute (60 seconds) for testing
    
    async def start(self):
        """Start the auto-renewal worker"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run_worker, daemon=True)
            self.thread.start()
            print("✅ Auto-renewal worker started")
    
    async def stop(self):
        """Stop the auto-renewal worker"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("✅ Auto-renewal worker stopped")
    
    def _run_worker(self):
        """Main worker loop"""
        while self.running:
            try:
                self._check_and_process_renewals()
            except Exception as e:
                print(f"❌ Auto-renewal worker error: {str(e)}")
            
            # Sleep for the check interval
            time.sleep(self.check_interval)
    
    def _check_and_process_renewals(self):
        """Check for plans expiring today (0 days remaining) and process auto-renewals"""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Check if auto_renew column exists
                cursor.execute("PRAGMA table_info(users)")
                columns = [col[1] for col in cursor.fetchall()]
                
                if 'auto_renew' not in columns:
                    # Auto-renewal feature not enabled in this database
                    return
                
                # Find users with auto_renew enabled and plans expiring TODAY (same day)
                # This checks if plan expiry is today or already passed
                cursor.execute('''
                    SELECT id, email, full_name, plan_id, plan_expiry_date, account_balance
                    FROM users 
                    WHERE auto_renew = 1 
                    AND plan_expiry_date IS NOT NULL
                    AND DATE(plan_expiry_date) <= DATE('now')
                ''')
                
                users_to_renew = cursor.fetchall()
                
                if users_to_renew:
                    print(f"\n🔄 Found {len(users_to_renew)} users for auto-renewal")
                
                for user_row in users_to_renew:
                    user_id = user_row['id']
                    email = user_row['email']
                    full_name = user_row['full_name']
                    current_plan_id = user_row['plan_id']
                    expiry_date = user_row['plan_expiry_date']
                    balance = user_row['account_balance']
                    
                    # Renew with the same plan (current_plan_id)
                    plan = next((p for p in PLANS if p.id == current_plan_id), None)
                    if not plan:
                        print(f"⚠️ Plan {current_plan_id} not found for user {email}")
                        self._send_renewal_failed_notification(
                            cursor, user_id, "Plan not found"
                        )
                        continue
                    
                    print(f"🔄 Processing auto-renewal for {email}: {plan.name} (₹{plan.price})")
                    
                    # Mock payment - no balance check or deduction needed
                    # All auto-renewal payments are simulated as successful
                    
                    # Process the renewal
                    try:
                        # Create order
                        order_id = str(uuid.uuid4())
                        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        cursor.execute('''
                            INSERT INTO orders (id, user_id, total_amount, status, created_at)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (order_id, user_id, plan.price, 'completed', created_at))
                        
                        # Create order item
                        order_item_id = str(uuid.uuid4())
                        new_expiry = (datetime.now() + timedelta(days=plan.validity_days)).strftime('%Y-%m-%d %H:%M:%S')
                        cursor.execute('''
                            INSERT INTO order_items (id, order_id, plan_id, quantity, price, activation_start, activation_end)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (order_item_id, order_id, plan.id, 1, plan.price, created_at, new_expiry))
                        
                        # Mock payment - no actual deduction
                        # Payment is simulated as successful automatically
                        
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
                        ''', (plan.id, new_expiry, plan.data_gb, plan.voice_minutes, plan.sms_count, user_id))
                        
                        # Send success notification only if expiry_alerts is enabled
                        if should_send_notification(cursor, user_id, 'expiry_alerts'):
                            notif_id = str(uuid.uuid4())
                            cursor.execute('''
                                INSERT INTO notifications (id, user_id, title, message, type, read_status)
                                VALUES (?, ?, ?, ?, ?, 0)
                            ''', (
                                notif_id,
                                user_id,
                                '✅ Auto-Renewal Successful',
                                f'Your {plan.name} plan has been automatically renewed for ₹{plan.price}. New expiry: {datetime.fromisoformat(new_expiry).strftime("%B %d, %Y")}',
                                'success'
                            ))
                        
                        conn.commit()
                        print(f"✅ Auto-renewal successful for {email}: {plan.name}")
                        
                    except Exception as e:
                        print(f"❌ Failed to process renewal for {email}: {str(e)}")
                        conn.rollback()
                        self._send_renewal_failed_notification(
                            cursor, user_id, f"Payment processing failed: {str(e)}"
                        )
                        conn.commit()
                
        except Exception as e:
            print(f"❌ Auto-renewal check error: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def _send_renewal_failed_notification(self, cursor, user_id, reason):
        """Send notification when auto-renewal fails - only if expiry_alerts is enabled"""
        try:
            # Check if user wants expiry alerts
            if should_send_notification(cursor, user_id, 'expiry_alerts'):
                notif_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO notifications (id, user_id, title, message, type, read_status)
                    VALUES (?, ?, ?, ?, ?, 0)
                ''', (
                    notif_id,
                    user_id,
                    '⚠️ Auto-Renewal Failed',
                    f'Your plan auto-renewal failed. Reason: {reason}. Please renew manually to avoid service interruption.',
                    'error'
                ))
        except Exception as e:
            print(f"❌ Failed to send renewal failed notification: {str(e)}")


# Initialize auto-renewal worker
auto_renewal_worker = AutoRenewalWorker()


if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 Starting Mobile Plan Management System")
    print("="*60)
    print("📍 Server: http://127.0.0.1:8000")
    print("📚 API Docs: http://127.0.0.1:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")

