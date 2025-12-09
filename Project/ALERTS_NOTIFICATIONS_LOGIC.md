# Alerts & Notifications - Implementation Logic

## 📋 Table of Contents
1. [Alert Logic](#alert-logic)
2. [Notification Logic](#notification-logic)
3. [Calculation Methods](#calculation-methods)
4. [Trigger Conditions](#trigger-conditions)
5. [Data Flow](#data-flow)
6. [Code Examples](#code-examples)

---

## 🚨 ALERT LOGIC

### Overview
Alerts are **dynamically generated** based on **real-time database queries** every time the endpoint is called.

### Implementation Steps

#### Step 1: Fetch Current Usage from Database
```python
# Query user's current usage data
cursor.execute("""
    SELECT data_used_gb, data_total_gb, voice_minutes, sms_count, plan_id
    FROM users 
    WHERE id = ?
""", (user_id,))

data_used = row['data_used_gb']        # Example: 9.42 GB
data_total = row['data_total_gb']      # Example: 12 GB
voice_remaining = row['voice_minutes']  # Example: 115 minutes (REMAINING!)
sms_remaining = row['sms_count']       # Example: 42 SMS (REMAINING!)
plan_id = row['plan_id']
```

**Key Point**: Database stores:
- ✅ `data_used_gb` = Amount USED
- ✅ `voice_minutes` = Amount REMAINING (not used!)
- ✅ `sms_count` = Amount REMAINING (not used!)

---

#### Step 2: Get Plan Totals
```python
# Get the user's plan to find total allocations
plan = get_plan_by_id(plan_id)  # Example: "Unlimited Max" plan

voice_total = plan.voice_minutes  # Example: 500 minutes
sms_total = plan.sms_count        # Example: 200 SMS
```

---

#### Step 3: Calculate USED Values
```python
# Data is straightforward (already stored as USED)
data_used = 9.42 GB
data_total = 12 GB

# Voice and SMS need calculation (stored as REMAINING)
voice_used = voice_total - voice_remaining
# 500 - 115 = 385 minutes used

sms_used = sms_total - sms_remaining
# 200 - 42 = 158 SMS used
```

**Formula**:
```
USED = TOTAL - REMAINING
```

---

#### Step 4: Calculate Percentages
```python
data_percent = (data_used / data_total) * 100
# (9.42 / 12) * 100 = 78.5%

voice_percent = (voice_used / voice_total) * 100
# (385 / 500) * 100 = 77.0%

sms_percent = (sms_used / sms_total) * 100
# (158 / 200) * 100 = 79.0%
```

---

#### Step 5: Generate Alerts Based on Thresholds
```python
alerts = []

# Data Alerts
if data_percent >= 90:
    alerts.append({
        "severity": "critical",
        "type": "data",
        "title": "Critical: Data Limit Almost Reached",
        "message": f"You've used {data_percent:.1f}% ({data_used}GB of {data_total}GB)"
    })
elif data_percent >= 75:
    alerts.append({
        "severity": "warning",
        "type": "data",
        "title": "High Data Usage",
        "message": f"You've used {data_percent:.1f}% of your data"
    })
elif data_percent >= 50:
    alerts.append({
        "severity": "info",
        "type": "data",
        "title": "Data Usage Update",
        "message": f"You've used {data_percent:.1f}% of your data"
    })

# Voice Alerts
if voice_percent >= 90:
    alerts.append({
        "severity": "critical",
        "type": "voice",
        "title": "Critical: Voice Minutes Almost Depleted",
        "message": f"Only {voice_remaining} minutes remaining out of {voice_total}!"
    })
elif voice_percent >= 75:
    alerts.append({
        "severity": "warning",
        "type": "voice",
        "title": "Voice Minutes Running Low",
        "message": f"You've used {voice_percent:.1f}% ({voice_used} of {voice_total} minutes)"
    })

# SMS Alerts
if sms_percent >= 90:
    alerts.append({
        "severity": "critical",
        "type": "sms",
        "title": "Critical: SMS Limit Reached",
        "message": f"Only {sms_remaining} SMS remaining out of {sms_total}!"
    })
elif sms_percent >= 75:
    alerts.append({
        "severity": "warning",
        "type": "sms",
        "title": "SMS Usage High",
        "message": f"You've used {sms_percent:.1f}% of your SMS allowance"
    })
```

---

#### Step 6: Return Alert Response
```python
return {
    "alerts": alerts,  # List of active alerts
    "usage": {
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
            "remaining": voice_remaining
        },
        "sms": {
            "used": sms_used,
            "total": sms_total,
            "percent": sms_percent,
            "remaining": sms_remaining
        }
    },
    "thresholds": {
        "warning": 75,
        "critical": 90
    }
}
```

---

### Alert Threshold Logic

| Usage Level | Data | Voice | SMS | Severity | Color |
|-------------|------|-------|-----|----------|-------|
| 0-49% | ❌ No alert | ❌ No alert | ❌ No alert | - | - |
| 50-74% | ℹ️ Info alert | ❌ No alert | ❌ No alert | Info | Blue |
| 75-89% | ⚠️ Warning | ⚠️ Warning | ⚠️ Warning | Warning | Yellow/Orange |
| 90-100% | 🔴 Critical | 🔴 Critical | 🔴 Critical | Critical | Red |

---

## 🔔 NOTIFICATION LOGIC

### Overview
Notifications are a **combination** of:
1. **Stored notifications** (from database)
2. **Dynamic notifications** (generated on-the-fly based on current state)

### Implementation Steps

#### Step 1: Fetch Stored Notifications from Database
```python
# Get notifications saved in the database
cursor.execute('''
    SELECT id, title, message, type, read_status, created_at
    FROM notifications 
    WHERE user_id = ?
    ORDER BY created_at DESC
''', (user_id,))

stored_notifications = []
read_notification_ids = set()

for row in cursor.fetchall():
    # Skip outdated low-balance alerts if balance is now fine
    if row['title'] == 'Account Balance Low' and current_balance >= 300:
        continue
    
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
```

**Stored Notification Examples**:
- Order confirmations
- Payment receipts
- Welcome messages
- Promotional offers
- System announcements

---

#### Step 2: Get Current Usage Data (Same as Alerts)
```python
# Fetch real-time usage
cursor.execute('''
    SELECT account_balance, data_used_gb, data_total_gb, 
           voice_minutes, sms_count, plan_id, plan_expiry_date
    FROM users WHERE id = ?
''', (user_id,))

# Get plan totals
plan = get_plan_by_id(plan_id)
voice_total = plan.voice_minutes
sms_total = plan.sms_count

# Calculate used values
voice_used = voice_total - voice_remaining
sms_used = sms_total - sms_remaining

# Calculate percentages
data_percent = (data_used / data_total) * 100
voice_percent = (voice_used / voice_total) * 100
sms_percent = (sms_used / sms_total) * 100
```

---

#### Step 3: Generate Dynamic Notifications

##### A. Plan Expiry Notification
```python
if plan_expiry_date and "expiry_alert" not in read_notification_ids:
    expiry_dt = datetime.fromisoformat(plan_expiry_date)
    days_until_expiry = (expiry_dt - datetime.now()).days
    
    if days_until_expiry <= 7:
        severity = "critical" if days_until_expiry <= 3 else "warning"
        notifications.append({
            "id": "expiry_alert",
            "title": "Plan Expiring Soon" if days_until_expiry > 3 else "Plan Expires Very Soon!",
            "message": f"Your plan expires in {days_until_expiry} day(s). Renew now!",
            "type": severity,
            "action": "renew_plan"
        })
```

**Logic**:
- Shows warning at **7 days before expiry**
- Becomes **critical** at **3 days**
- Changes to **"Plan Expired"** after expiry date

---

##### B. Data Usage Notification
```python
if "data_alert" not in read_notification_ids and data_total > 0:
    if data_percent >= 90:
        notifications.append({
            "id": "data_alert",
            "title": "Critical: Data Limit Reached",
            "message": f"You've used {data_percent:.1f}% ({data_used:.2f}GB of {data_total}GB)! Consider upgrading.",
            "type": "critical",
            "action": "upgrade_plan"
        })
    elif data_percent >= 75:
        notifications.append({
            "id": "data_alert",
            "title": "High Data Usage",
            "message": f"You've used {data_percent:.1f}% of your data allowance.",
            "type": "warning",
            "action": "view_usage"
        })
```

**Logic**:
- **75-89%**: Warning notification
- **90%+**: Critical notification
- Only shows if **not already read/dismissed**

---

##### C. Voice Usage Notification
```python
if "voice_alert" not in read_notification_ids and voice_total > 0:
    if voice_percent >= 90:
        notifications.append({
            "id": "voice_alert",
            "title": "Critical: Voice Minutes Low",
            "message": f"Only {voice_remaining} minutes remaining out of {voice_total}!",
            "type": "critical",
            "action": "add_addon"
        })
    elif voice_percent >= 75:
        notifications.append({
            "id": "voice_alert",
            "title": "Voice Minutes Running Low",
            "message": f"You've used {voice_percent:.1f}% ({voice_used} of {voice_total} minutes).",
            "type": "warning",
            "action": "view_usage"
        })
```

**Logic**:
- Shows **remaining** count in critical messages
- Shows **used** count in warning messages
- Action button: "Add Voice Booster"

---

##### D. SMS Usage Notification
```python
if "sms_alert" not in read_notification_ids and sms_total > 0:
    if sms_percent >= 90:
        notifications.append({
            "id": "sms_alert",
            "title": "Critical: SMS Limit Reached",
            "message": f"Only {sms_remaining} SMS remaining out of {sms_total}!",
            "type": "critical",
            "action": "add_addon"
        })
    elif sms_percent >= 75:
        notifications.append({
            "id": "sms_alert",
            "title": "SMS Usage High",
            "message": f"You've used {sms_percent:.1f}% ({sms_used} of {sms_total} SMS).",
            "type": "warning",
            "action": "view_usage"
        })
```

---

##### E. Low Balance Notification
```python
if "balance_alert" not in read_notification_ids and current_balance < 300:
    notifications.append({
        "id": "balance_alert",
        "title": "Low Account Balance",
        "message": f"Your account balance is ₹{current_balance:.2f}. Recharge soon!",
        "type": "warning",
        "action": "recharge"
    })
```

**Logic**:
- Triggers when balance < ₹300
- Only shows if not dismissed

---

#### Step 4: Combine and Return
```python
# Merge stored and dynamic notifications
all_notifications = stored_notifications + notifications

return all_notifications
```

---

### Mark Notification as Read Logic

```python
@app.post("/notifications/{notification_id}/mark-read")
async def mark_notification_read(notification_id: str, user_id: int):
    # Try to update existing stored notification
    cursor.execute('''
        UPDATE notifications 
        SET read_status = 1
        WHERE id = ? AND user_id = ?
    ''', (notification_id, user_id))
    
    rows_updated = cursor.rowcount
    
    # If it's a dynamic notification (not in DB), insert a read record
    if rows_updated == 0 and notification_id in ["expiry_alert", "data_alert", "voice_alert", "sms_alert", "balance_alert"]:
        cursor.execute('''
            INSERT INTO notifications (id, user_id, title, message, type, read_status, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
        ''', (notification_id, user_id, "Alert Dismissed", "...", "info", datetime.now()))
    
    conn.commit()
    return {"message": "Notification marked as read"}
```

**Logic**:
- If notification exists in DB → update `read_status = 1`
- If dynamic notification → insert a record with `read_status = 1`
- This prevents the same dynamic notification from showing again

---

## 🧮 CALCULATION METHODS

### Method 1: Data Usage (Stored as USED)
```python
# Database already stores USED amount
data_used = user.data_used_gb      # Example: 9.42 GB
data_total = user.data_total_gb    # Example: 12 GB

# Calculate percentage
data_percent = (data_used / data_total) * 100  # 78.5%

# Calculate remaining
data_remaining = data_total - data_used  # 2.58 GB
```

---

### Method 2: Voice/SMS Usage (Stored as REMAINING)
```python
# Database stores REMAINING amount
voice_remaining = user.voice_minutes  # Example: 115 minutes
sms_remaining = user.sms_count        # Example: 42 SMS

# Get plan totals
voice_total = plan.voice_minutes  # Example: 500 minutes
sms_total = plan.sms_count        # Example: 200 SMS

# Calculate USED
voice_used = voice_total - voice_remaining  # 500 - 115 = 385
sms_used = sms_total - sms_remaining        # 200 - 42 = 158

# Calculate percentages
voice_percent = (voice_used / voice_total) * 100  # 77.0%
sms_percent = (sms_used / sms_total) * 100        # 79.0%
```

**Why Different Storage Methods?**
- **Data**: Typically tracked as cumulative usage (how much you've used)
- **Voice/SMS**: Typically tracked as remaining balance (how much you have left)
- This mirrors real telecom systems!

---

## 🎯 TRIGGER CONDITIONS

### Alert Triggers

| Condition | Data | Voice | SMS | Plan Expiry | Balance |
|-----------|------|-------|-----|-------------|---------|
| **Info** | ≥50% | - | - | - | - |
| **Warning** | ≥75% | ≥75% | ≥75% | ≤7 days | <₹300 |
| **Critical** | ≥90% | ≥90% | ≥90% | ≤3 days | - |

### Notification Triggers

All notifications use the **same thresholds** as alerts, but with additional logic:

1. **Check if already read/dismissed**
   ```python
   if "data_alert" not in read_notification_ids:
       # Generate notification
   ```

2. **Check current state**
   ```python
   if data_percent >= 75:
       # Trigger notification
   ```

3. **Skip outdated notifications**
   ```python
   if title == 'Account Balance Low' and balance >= 300:
       continue  # Don't show anymore
   ```

---

## 🔄 DATA FLOW

### Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  1. User Dashboard/Notification Request                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  2. Backend API Endpoint Called                              │
│     • GET /usage/alerts                                      │
│     • GET /notifications/                                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Query Database for Current User Data                     │
│     SELECT data_used_gb, data_total_gb, voice_minutes,      │
│            sms_count, plan_id, plan_expiry_date             │
│     FROM users WHERE id = ?                                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Get Plan Details                                         │
│     plan = get_plan_by_id(plan_id)                          │
│     voice_total = plan.voice_minutes                        │
│     sms_total = plan.sms_count                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  5. Calculate USED Values                                    │
│     • data_used = (from DB)                                 │
│     • voice_used = voice_total - voice_remaining            │
│     • sms_used = sms_total - sms_remaining                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  6. Calculate Percentages                                    │
│     • data_percent = (used / total) * 100                   │
│     • voice_percent = (used / total) * 100                  │
│     • sms_percent = (used / total) * 100                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  7. Apply Threshold Logic                                    │
│     if percent >= 90: severity = "critical"                 │
│     elif percent >= 75: severity = "warning"                │
│     elif percent >= 50: severity = "info"                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  8. Generate Alerts/Notifications                            │
│     • Create alert objects with title, message, severity    │
│     • Filter out already-read notifications                 │
│     • Add action buttons (upgrade, add addon, etc.)         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  9. Return Response to Frontend                              │
│     {                                                        │
│       "alerts": [...],                                       │
│       "usage": {...},                                        │
│       "thresholds": {...}                                    │
│     }                                                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  10. Frontend Displays                                       │
│      • Alerts on Dashboard                                   │
│      • Notifications in Bell Icon                            │
│      • Update badge counts                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 💻 CODE EXAMPLES

### Example 1: Complete Alert Generation

```python
@app.get("/usage/alerts")
async def get_usage_alerts(current_user: User):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Step 1: Get current usage
        cursor.execute("""
            SELECT data_used_gb, data_total_gb, voice_minutes, sms_count, plan_id
            FROM users WHERE id = ?
        """, (current_user.id,))
        
        row = cursor.fetchone()
        data_used = row[0] or 0
        data_total = row[1] or 0
        voice_remaining = row[2] or 0
        sms_remaining = row[3] or 0
        plan_id = row[4]
        
        # Step 2: Get plan totals
        voice_total = 0
        sms_total = 0
        if plan_id:
            plan = next((p for p in PLANS if p.id == plan_id), None)
            if plan:
                voice_total = plan.voice_minutes
                sms_total = plan.sms_count
        
        # Step 3: Calculate used values
        voice_used = max(0, voice_total - voice_remaining)
        sms_used = max(0, sms_total - sms_remaining)
        
        # Step 4: Calculate percentages
        data_percent = (data_used / data_total * 100) if data_total > 0 else 0
        voice_percent = (voice_used / voice_total * 100) if voice_total > 0 else 0
        sms_percent = (sms_used / sms_total * 100) if sms_total > 0 else 0
        
        # Step 5: Generate alerts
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
        
        # Voice alerts
        if voice_percent >= 90:
            alerts.append({
                "id": "alert_voice_critical",
                "type": "voice",
                "severity": "critical",
                "message": f"Critical: Only {voice_remaining} minutes remaining!",
                "usage_percent": voice_percent,
                "remaining": voice_remaining
            })
        elif voice_percent >= 75:
            alerts.append({
                "id": "alert_voice_warning",
                "type": "voice",
                "severity": "warning",
                "message": f"Warning: You've used {voice_percent:.1f}% of voice minutes.",
                "usage_percent": voice_percent,
                "remaining": voice_remaining
            })
        
        # SMS alerts (similar pattern)
        # ...
        
        # Step 6: Return response
        return {
            "alerts": alerts,
            "usage": {
                "data": {"used": data_used, "total": data_total, "percent": data_percent},
                "voice": {"used": voice_used, "total": voice_total, "percent": voice_percent},
                "sms": {"used": sms_used, "total": sms_total, "percent": sms_percent}
            },
            "thresholds": {"warning": 75, "critical": 90}
        }
```

---

### Example 2: Complete Notification Generation

```python
@app.get("/notifications/")
async def get_notifications(current_user: User):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Step 1: Get stored notifications
        cursor.execute('''
            SELECT id, title, message, type, read_status, created_at
            FROM notifications WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (current_user.id,))
        
        stored_notifications = []
        read_ids = set()
        
        for row in cursor.fetchall():
            stored_notifications.append({
                "id": row['id'],
                "title": row['title'],
                "message": row['message'],
                "type": row['type'],
                "read": bool(row['read_status']),
                "created_at": row['created_at']
            })
            if row['read_status']:
                read_ids.add(row['id'])
        
        # Step 2: Get current usage (same as alerts)
        cursor.execute('''
            SELECT data_used_gb, data_total_gb, voice_minutes, sms_count, 
                   plan_id, plan_expiry_date, account_balance
            FROM users WHERE id = ?
        ''', (current_user.id,))
        
        user_data = cursor.fetchone()
        # ... (calculate percentages)
        
        # Step 3: Generate dynamic notifications
        dynamic_notifications = []
        
        # Plan expiry
        if "expiry_alert" not in read_ids and plan_expiry_date:
            days_remaining = (plan_expiry_date - datetime.now()).days
            if days_remaining <= 7:
                dynamic_notifications.append({
                    "id": "expiry_alert",
                    "title": "Plan Expiring Soon",
                    "message": f"Your plan expires in {days_remaining} days.",
                    "type": "warning",
                    "action": "renew_plan"
                })
        
        # Data usage
        if "data_alert" not in read_ids and data_percent >= 75:
            dynamic_notifications.append({
                "id": "data_alert",
                "title": "High Data Usage",
                "message": f"You've used {data_percent:.1f}% of your data.",
                "type": "warning" if data_percent < 90 else "critical"
            })
        
        # Voice usage
        if "voice_alert" not in read_ids and voice_percent >= 75:
            dynamic_notifications.append({
                "id": "voice_alert",
                "title": "Voice Minutes Running Low",
                "message": f"You've used {voice_percent:.1f}% of voice minutes.",
                "type": "warning" if voice_percent < 90 else "critical"
            })
        
        # Combine and return
        return stored_notifications + dynamic_notifications
```

---

## 🎯 KEY LOGIC SUMMARY

### Alerts
1. ✅ **Real-time calculation** on every request
2. ✅ **No storage** - generated dynamically
3. ✅ **Cannot be dismissed** - disappear when usage drops
4. ✅ **Multiple thresholds** (50%, 75%, 90%)
5. ✅ **Immediate visibility** on dashboard

### Notifications
1. ✅ **Hybrid system** - stored + dynamic
2. ✅ **Can be dismissed** - tracked in database
3. ✅ **Prevents duplicates** - checks if already read
4. ✅ **Event-based** - created when threshold crossed
5. ✅ **Persistent** - stays until user dismisses

### Calculations
1. ✅ **Data**: Direct from database (stored as USED)
2. ✅ **Voice/SMS**: Calculated from REMAINING (USED = TOTAL - REMAINING)
3. ✅ **Percentages**: (USED / TOTAL) × 100
4. ✅ **Plan Totals**: Fetched from plan definition
5. ✅ **Real-time**: Updated every 3 seconds with usage simulator

---

## 🔧 Configuration

### Thresholds (Easily Adjustable)
```python
THRESHOLDS = {
    "info": 50,      # For data only
    "warning": 75,   # For all resources
    "critical": 90   # For all resources
}

LOW_BALANCE_THRESHOLD = 300  # Rupees
PLAN_EXPIRY_WARNING_DAYS = 7  # Days
PLAN_EXPIRY_CRITICAL_DAYS = 3  # Days
```

### Alert/Notification Types
```python
ALERT_TYPES = ["data", "voice", "sms", "plan_expiry", "balance"]
SEVERITIES = ["info", "warning", "critical"]
ACTIONS = ["view_usage", "upgrade_plan", "add_addon", "renew_plan", "recharge"]
```

---

This comprehensive logic ensures users are always aware of their usage status through both immediate alerts and persistent notifications! 🎉
