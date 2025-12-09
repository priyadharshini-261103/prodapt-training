# Alerts vs Notifications - Explained

## 📊 ALERTS (`/usage/alerts`)

### What Are Alerts?
**Alerts** are **real-time usage warnings** that appear on the **Dashboard page** to show the current status of your plan resources.

### Where Do They Appear?
- **Dashboard page** - in an "Alerts" or "Usage Status" section
- Usually displayed as **cards or banners** at the top of the dashboard
- Show **current snapshot** of usage status

### Purpose
- ⚠️ **Immediate visibility** of resource consumption
- 📈 **Real-time monitoring** of data, voice, and SMS usage
- 🎯 **Quick overview** without clicking anywhere
- 📊 **Visual indicators** (progress bars, percentages, color codes)

### Example Alert Display on Dashboard:
```
┌─────────────────────────────────────────────────┐
│ ⚠️ High Data Usage                              │
│ You've used 78.5% of your data allowance.       │
│ [View Details]                                   │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│ 🔴 Critical: Voice Minutes Almost Depleted      │
│ Only 50 minutes remaining out of 500!           │
│ [Add Voice Booster]                              │
└─────────────────────────────────────────────────┘
```

### Alert Response Structure:
```json
{
  "alerts": [
    {
      "id": "alert_data_warning",
      "type": "data",
      "severity": "warning",
      "message": "You've used 78.5% of your data.",
      "usage_percent": 78.5,
      "remaining": 2.58
    }
  ],
  "usage": {
    "data": {
      "used": 9.42,
      "total": 12.0,
      "percent": 78.5,
      "remaining": 2.58
    },
    "voice": {...},
    "sms": {...}
  },
  "thresholds": {
    "warning": 75,
    "critical": 90
  }
}
```

### Key Characteristics:
✅ **Always visible** on dashboard  
✅ **Auto-updates** every 3 seconds during simulation  
✅ **No interaction needed** - just informational  
✅ **Multiple alerts** can show at once  
✅ **Cannot be dismissed** - they disappear when usage drops below threshold  

---

## 🔔 NOTIFICATIONS (`/notifications/`)

### What Are Notifications?
**Notifications** are **event-based messages** that appear in the **notification bell icon** (🔔) in the header/navigation bar.

### Where Do They Appear?
- **Bell icon (🔔)** in the top navigation bar
- Shows **count badge** (e.g., 🔔3) indicating unread notifications
- Opens a **dropdown panel** or **dedicated Notifications page** when clicked
- Persistent until **manually dismissed** by the user

### Purpose
- 📬 **Inbox for important messages** (like email notifications)
- 🕐 **Historical record** of events and alerts
- ✅ **User can mark as read/dismiss** each notification
- 📋 **Includes promotional offers**, system announcements, order confirmations

### Example Notification Panel:
```
┌─────────────────────────────────────────────────┐
│  🔔 Notifications (5 unread)                    │
├─────────────────────────────────────────────────┤
│ 🔴 Critical: Data Limit Reached                 │
│ You've used 92.3% (11.08GB of 12GB) of your    │
│ data! Consider upgrading.                       │
│ 2 minutes ago                              [✕]  │
├─────────────────────────────────────────────────┤
│ 📞 Voice Minutes Running Low                    │
│ You've used 77.2% (386 of 500 minutes).        │
│ 5 minutes ago                              [✕]  │
├─────────────────────────────────────────────────┤
│ 📅 Plan Expiring Soon                           │
│ Your plan expires in 5 days. Renew now!        │
│ Today, 9:30 AM                             [✕]  │
├─────────────────────────────────────────────────┤
│ 🎉 Special Renewal Offer                        │
│ Renew your plan now and get 10% off!           │
│ Yesterday                                  [✕]  │
└─────────────────────────────────────────────────┘
```

### Notification Response Structure:
```json
[
  {
    "id": "data_alert",
    "title": "Critical: Data Limit Reached",
    "message": "You've used 92.3% (11.08GB of 12GB)...",
    "type": "critical",
    "read": false,
    "created_at": "2025-11-03T14:30:00",
    "action": "upgrade_plan"
  },
  {
    "id": "notif_12345",
    "title": "Order Confirmed",
    "message": "Your order #ORD-001 has been confirmed.",
    "type": "success",
    "read": true,
    "created_at": "2025-11-02T10:15:00"
  }
]
```

### Types of Notifications:

#### 1. **Dynamic Real-Time Notifications** (Generated on-the-fly)
- Plan expiry warnings
- Data/Voice/SMS usage alerts
- Low balance warnings

#### 2. **Stored Notifications** (Saved in database)
- Order confirmations
- Payment receipts
- Promotional offers
- System announcements
- Welcome messages

### Key Characteristics:
✅ **User must click to view** (bell icon)  
✅ **Can be dismissed/marked as read**  
✅ **Persists until dismissed** (won't auto-disappear)  
✅ **Shows count badge** on bell icon  
✅ **Includes timestamps** (when notification was created)  
✅ **Mixed types**: alerts + promotions + system messages  

---

## 🆚 Side-by-Side Comparison

| Feature | Alerts | Notifications |
|---------|--------|---------------|
| **Location** | Dashboard page | Bell icon (🔔) in header |
| **Visibility** | Always visible on dashboard | Hidden until bell is clicked |
| **Purpose** | Real-time usage monitoring | Message inbox |
| **Dismissible?** | ❌ No | ✅ Yes |
| **Persistence** | Auto-disappears when resolved | Stays until dismissed |
| **Count Badge** | ❌ No | ✅ Yes (e.g., 🔔5) |
| **Updates** | Every 3 seconds (live) | On new events |
| **User Action** | Just view | Can mark read/dismiss |
| **Content Types** | Usage warnings only | Alerts + Promos + Orders |
| **Timestamps** | Current status | Shows "5 min ago", "Yesterday" |
| **Multiple Items** | Shows all active alerts | Shows history of notifications |

---

## 🎯 When to Use Each

### Use ALERTS for:
- ✅ **Current status monitoring** ("What's happening NOW?")
- ✅ **Critical information** that needs immediate attention
- ✅ **Visual dashboards** with progress indicators
- ✅ **Real-time data** that changes frequently
- ✅ **Technical metrics** (percentages, remaining amounts)

### Use NOTIFICATIONS for:
- ✅ **Event-based messages** ("Something happened!")
- ✅ **Historical records** ("What happened in the past?")
- ✅ **User actions required** (renewal reminders, payment due)
- ✅ **Marketing content** (promotional offers)
- ✅ **System announcements** (maintenance, new features)
- ✅ **Transaction confirmations** (order placed, payment received)

---

## 📱 Real-World Analogy

### Alerts = **Car Dashboard Warning Lights**
- 🚗 Always visible while driving
- ⛽ Low fuel warning (can't dismiss it)
- 🌡️ Engine temperature (shows real-time status)
- ❌ Can't turn them off - they disappear when issue is resolved

### Notifications = **Phone Text Messages / Email**
- 📱 Badge shows count of unread messages
- ✅ You can read and delete them
- 📥 Stays in inbox until you clear it
- 🕐 Shows timestamp of when it arrived
- 📬 Mix of important alerts + promotional messages

---

## 🔄 How They Work Together in Your App

### Scenario: User reaches 80% data usage

1. **ALERT appears on Dashboard:**
   ```
   ⚠️ High Data Usage
   You've used 80.0% of your data allowance.
   ```
   - Shows immediately when user opens dashboard
   - Updates live every 3 seconds
   - Cannot be dismissed

2. **NOTIFICATION sent to bell icon:**
   ```
   🔔1 (badge appears)
   
   [User clicks bell]
   
   ⚠️ High Data Usage
   You've used 80.0% of your data allowance.
   5 minutes ago                              [✕]
   ```
   - Persists until user dismisses it
   - User can mark as read
   - Shows when the alert was triggered

### Scenario: User at 95% data usage (Critical!)

1. **ALERT shows on Dashboard (RED/Critical):**
   ```
   🔴 Critical: Data Limit Almost Reached
   You've used 95.0% (11.4GB of 12GB) of your data!
   [Upgrade Plan]
   ```

2. **NOTIFICATION sent:**
   ```
   🔔1
   
   🔴 Critical: Data Limit Reached
   You've used 95.0% (11.4GB of 12GB) of your data!
   Consider upgrading.
   Just now                                   [✕]
   ```

3. **Both exist simultaneously:**
   - Dashboard alert shows current status
   - Notification inbox has record of the event
   - User can dismiss notification but alert remains until usage drops

---

## 🎨 UI/UX Benefits

### Alerts (Dashboard)
- ⚡ **Instant awareness** - no clicking needed
- 📊 **Visual progress** - see bars, charts, percentages
- 🎯 **Focused on current state** - "What's my status NOW?"

### Notifications (Bell Icon)
- 🔔 **Unobtrusive** - doesn't clutter the screen
- 📜 **Historical context** - see what happened over time
- ✅ **User control** - can clear when done
- 📬 **Central hub** - all messages in one place

---

## 💡 Summary

**ALERTS** = Real-time dashboard warnings (always visible, auto-updating)  
**NOTIFICATIONS** = Message inbox (hidden, user-controlled, persistent)

Both work together to give users:
- 🔴 Immediate awareness (Alerts)
- 📋 Historical tracking (Notifications)
- ⚡ Real-time updates (Alerts)
- ✅ User control (Notifications)

This creates a comprehensive monitoring and communication system for your mobile plan management app! 🎉
