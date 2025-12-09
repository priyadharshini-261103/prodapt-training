# 📱 Notification System - Complete Explanation

## 🎯 How It Works (Based on Your Requirements)

### Alert Toggles in Profile → Alerts Tab

#### 1️⃣ **Data Usage Alerts** Toggle
**Controls**: Whether usage-related notifications are **created** in the app

- **ON** ✅ → System creates notifications for:
  - Data usage at 75% and 90%
  - Voice minutes at 75% and 90%
  - SMS usage at 75% and 90%
  - Add-on activations
  
- **OFF** ❌ → System does NOT create these notifications at all

**Impact**: In-app notifications (the bell icon)

---

#### 2️⃣ **Plan Expiry Alerts** Toggle  
**Controls**: Whether expiry-related notifications are **created** in the app

- **ON** ✅ → System creates notifications for:
  - Plan expiring in 7 days
  - Plan expiring in 3 days
  - Plan activated
  - Scheduled activation
  - Auto-renewal success
  - Auto-renewal failure
  
- **OFF** ❌ → System does NOT create these notifications at all

**Impact**: In-app notifications (the bell icon)

---

#### 3️⃣ **Email & SMS Notifications** Toggle
**Controls**: Delivery method preference (NOT notification creation)

- **ON** ✅ → User prefers to receive alerts via:
  - Email messages
  - SMS text messages
  - (In addition to in-app notifications)
  
- **OFF** ❌ → User does NOT want:
  - Email notifications
  - SMS notifications
  - (But still gets in-app notifications if alert type is enabled)

**Impact**: Just stores the preference - actual email/SMS sending would be implemented later

---

## 📊 Notification Types & Categories

### Category: `usage_alerts`
Controlled by: **Data Usage Alerts** toggle

| Notification | When | Created If Toggle ON |
|-------------|------|---------------------|
| Data usage 75% | Usage reaches 75% | ✅ Yes |
| Data usage 90% | Usage reaches 90% | ✅ Yes |
| Voice usage 75% | Minutes reach 75% | ✅ Yes |
| Voice usage 90% | Minutes reach 90% | ✅ Yes |
| SMS usage 75% | SMS reach 75% | ✅ Yes |
| SMS usage 90% | SMS reach 90% | ✅ Yes |
| Add-on activated | When booster added | ✅ Yes |

### Category: `expiry_alerts`
Controlled by: **Plan Expiry Alerts** toggle

| Notification | When | Created If Toggle ON |
|-------------|------|---------------------|
| Plan expiring soon | 7 days before | ✅ Yes |
| Plan expires very soon | 3 days before | ✅ Yes |
| Plan activated | Immediate activation | ✅ Yes |
| Scheduled activation | Queued plan created | ✅ Yes |
| Auto-renewal success | Plan renewed | ✅ Yes |
| Auto-renewal failed | Renewal failed | ✅ Yes |

### Category: `promotional`
(Currently not exposed in UI, defaults to OFF)

| Notification | When | Created If Toggle ON |
|-------------|------|---------------------|
| Special offers | Marketing campaigns | ✅ Yes |
| Discount codes | Promotional events | ✅ Yes |

### Always Sent (No Toggle)
These are **transaction confirmations**, not alerts:

| Notification | When | Always Created |
|-------------|------|----------------|
| Order successful | Order completed | ✅ Always |
| Payment successful | Payment processed | ✅ Always |

---

## 🔄 Complete Flow Examples

### Example 1: User wants ALL notifications
**Settings**:
- Data Usage Alerts: ✅ ON
- Plan Expiry Alerts: ✅ ON  
- Email & SMS: ✅ ON

**Result**:
- ✅ Gets all usage notifications (in-app)
- ✅ Gets all expiry notifications (in-app)
- ✅ Email/SMS preference stored for future implementation
- ✅ Gets order confirmations (in-app)

---

### Example 2: User doesn't want usage alerts
**Settings**:
- Data Usage Alerts: ❌ OFF
- Plan Expiry Alerts: ✅ ON
- Email & SMS: ✅ ON

**Result**:
- ❌ No usage notifications created (not in database, not displayed)
- ✅ Gets expiry notifications (in-app)
- ✅ Email/SMS preference stored
- ✅ Gets order confirmations (in-app)

---

### Example 3: User wants only in-app notifications (no email/SMS)
**Settings**:
- Data Usage Alerts: ✅ ON
- Plan Expiry Alerts: ✅ ON
- Email & SMS: ❌ OFF

**Result**:
- ✅ Gets all usage notifications (in-app only)
- ✅ Gets all expiry notifications (in-app only)
- ❌ Email/SMS preference OFF (won't send email/SMS when implemented)
- ✅ Gets order confirmations (in-app)

---

### Example 4: User wants NO alerts at all (only transaction confirmations)
**Settings**:
- Data Usage Alerts: ❌ OFF
- Plan Expiry Alerts: ❌ OFF
- Email & SMS: ❌ OFF

**Result**:
- ❌ No usage notifications created
- ❌ No expiry notifications created
- ❌ No email/SMS will be sent
- ✅ Still gets order confirmations (transaction receipts always sent)

---

## 🗄️ Database Structure

### `notification_preferences` column (JSON):
```json
{
  "usage_alerts": true,      // Controls usage notification CREATION
  "expiry_alerts": true,      // Controls expiry notification CREATION
  "email": true,              // Delivery preference only
  "sms": true,                // Delivery preference only
  "push": true,               // Delivery preference only
  "promotional": false        // Controls promotional notification CREATION
}
```

---

## 🛠️ Backend Implementation

### File: `working_server.py`

#### Helper Function (Line 3231):
```python
def should_send_notification(cursor, user_id, notification_category):
    """Check if notification should be created based on preferences"""
    # Loads notification_preferences from database
    # Returns True/False for categories: usage_alerts, expiry_alerts, promotional
    # Does NOT check email/sms/push (those are delivery preferences)
```

#### Notification Creation Points:

1. **Add-on Activation** (Line ~1727):
```python
if should_send_notification(cursor, current_user.id, 'usage_alerts'):
    # Create notification
```

2. **Scheduled Activation** (Line ~1753):
```python
if should_send_notification(cursor, current_user.id, 'expiry_alerts'):
    # Create notification
```

3. **Plan Activated** (Line ~1780):
```python
if should_send_notification(cursor, current_user.id, 'expiry_alerts'):
    # Create notification
```

4. **Order Successful** (Line ~1806):
```python
# Always create - it's a transaction confirmation, not an alert
cursor.execute('INSERT INTO notifications ...')
```

5. **Auto-Renewal Success** (Line ~3352):
```python
if should_send_notification(cursor, user_id, 'expiry_alerts'):
    # Create notification
```

6. **Auto-Renewal Failed** (Line ~3387):
```python
if should_send_notification(cursor, user_id, 'expiry_alerts'):
    # Create notification
```

---

## ✅ What Happens When You Toggle

### When You Toggle "Data Usage Alerts" OFF:
1. Frontend sends API request to save preferences
2. Backend saves `usage_alerts: false` to database
3. **Future notifications**:
   - ❌ Data usage alerts NOT created
   - ❌ Voice usage alerts NOT created
   - ❌ SMS usage alerts NOT created
   - ❌ Add-on activation alerts NOT created
4. **Existing notifications**: Still visible (created before toggle)
5. **In-app display**: Real-time dynamic alerts still filtered out

### When You Toggle "Plan Expiry Alerts" OFF:
1. Frontend sends API request to save preferences
2. Backend saves `expiry_alerts: false` to database
3. **Future notifications**:
   - ❌ Expiry warnings NOT created
   - ❌ Auto-renewal updates NOT created
   - ❌ Activation confirmations NOT created
4. **Existing notifications**: Still visible (created before toggle)
5. **In-app display**: Real-time dynamic alerts still filtered out

### When You Toggle "Email & SMS Notifications" OFF:
1. Frontend sends API request to save preferences
2. Backend saves `email: false, sms: false` to database
3. **In-app notifications**: Still created and displayed normally
4. **Email/SMS delivery**: Preference stored for future implementation
5. **No impact on notification creation**: Only affects delivery method

---

## 🧪 Testing Scenarios

### Test 1: Verify Usage Alerts Toggle
1. Enable all alerts
2. Check current data usage
3. Toggle "Data Usage Alerts" OFF
4. Increase data usage (wait or modify database)
5. ✅ No new usage notifications should appear
6. Toggle "Data Usage Alerts" ON
7. Increase data usage again
8. ✅ Usage notifications should now appear

### Test 2: Verify Expiry Alerts Toggle
1. Toggle "Plan Expiry Alerts" OFF
2. Set plan expiry to 5 days from now
3. Refresh page
4. ✅ No expiry warning should appear
5. Toggle "Plan Expiry Alerts" ON
6. Refresh page
7. ✅ Expiry warning should now appear

### Test 3: Verify Email/SMS Toggle Independence
1. Toggle "Email & SMS Notifications" OFF
2. Data Usage Alerts: ON, Plan Expiry: ON
3. Trigger usage or expiry alert
4. ✅ Alert still appears in-app (bell icon)
5. ✅ Preference saved in database

---

## 📝 Summary

| Toggle | Controls | Affects In-App | Affects Email/SMS |
|--------|----------|----------------|-------------------|
| Data Usage Alerts | Notification **creation** | ✅ Yes | N/A |
| Plan Expiry Alerts | Notification **creation** | ✅ Yes | N/A |
| Email & SMS | Delivery **preference** | ❌ No | ✅ Yes (future) |

**Key Point**: 
- Alert toggles (usage, expiry) → Control whether notifications are **created**
- Delivery toggle (email/SMS) → Only stores **delivery preference**, doesn't affect creation

---

**Status**: ✅ **Working as designed** - System respects your requirements!
