# Types of Alerts & Notifications in the System

## 🚨 ALERTS (Dashboard Display)

### 1. **Data Usage Alerts** 📊

#### Info Alert (50-74% usage)
```
ℹ️ Data Usage Update
You've used 65.0% of your data.
Remaining: 4.2 GB
```

#### Warning Alert (75-89% usage)
```
⚠️ High Data Usage
You've used 78.5% of your data allowance.
Remaining: 2.58 GB
[View Details]
```

#### Critical Alert (90-100% usage)
```
🔴 Critical: Data Limit Almost Reached
You've used 92.3% (11.08GB of 12GB) of your data allowance.
Remaining: 0.92 GB
[Upgrade Plan]
```

---

### 2. **Voice Minutes Alerts** 📞

#### Warning Alert (75-89% usage)
```
⚠️ Voice Minutes Running Low
You've used 77.0% (385 of 500 minutes).
Remaining: 115 minutes
[Add Voice Booster]
```

#### Critical Alert (90-100% usage)
```
🔴 Critical: Voice Minutes Almost Depleted
Only 50 minutes remaining out of 500! You've used 90.0%.
[Add Voice Booster]
```

---

### 3. **SMS Usage Alerts** 💬

#### Warning Alert (75-89% usage)
```
⚠️ SMS Usage High
You've used 79.0% of your SMS allowance.
Remaining: 42 SMS
[Add SMS Pack]
```

#### Critical Alert (90-100% usage)
```
🔴 Critical: SMS Limit Reached
Only 20 SMS remaining out of 200! You've used 90.0%.
[Add SMS Pack]
```

---

### 4. **Alert Summary**
The system also provides an alert summary count:
```json
{
  "critical_alerts": 2,
  "data_alerts": 1,
  "voice_alerts": 1,
  "expiry_alerts": 0
}
```

---

## 🔔 NOTIFICATIONS (Bell Icon)

### 1. **Plan Expiry Notifications** 📅

#### Warning (7 days before expiry)
```
⚠️ Plan Expiring Soon
Your plan expires in 5 days. Renew now to avoid service interruption.
[Renew Now]
```

#### Critical (3 days or less)
```
🔴 Plan Expires Very Soon!
Your plan expires in 2 days. Renew now to avoid service interruption.
[Renew Now]
```

#### Expired Plan
```
🔴 Plan Expired
Your plan has expired. Renew now to restore service.
[Renew Now]
```

---

### 2. **Data Usage Notifications** 📊

#### Warning (75-89% usage)
```
⚠️ High Data Usage
You've used 78.5% of your data allowance.
[View Usage]
```

#### Critical (90%+ usage)
```
🔴 Critical: Data Limit Reached
You've used 92.3% (11.08GB of 12GB) of your data! Consider upgrading.
[Upgrade Plan]
```

---

### 3. **Voice Usage Notifications** 📞

#### Warning (75-89% usage)
```
⚠️ Voice Minutes Running Low
You've used 77.2% (386 of 500 minutes).
[View Usage]
```

#### Critical (90%+ usage)
```
🔴 Critical: Voice Minutes Low
Only 50 minutes remaining out of 500 minutes! Consider adding a voice booster.
[Add Addon]
```

---

### 4. **SMS Usage Notifications** 💬

#### Warning (75-89% usage)
```
⚠️ SMS Usage High
You've used 79.0% (158 of 200 SMS).
[View Usage]
```

#### Critical (90%+ usage)
```
🔴 Critical: SMS Limit Reached
Only 20 SMS remaining out of 200! Add an SMS pack to continue.
[Add Addon]
```

---

### 5. **Low Balance Notification** 💰

```
⚠️ Low Account Balance
Your account balance is ₹245.00. Recharge soon to ensure uninterrupted service.
[Recharge]
```
*Triggers when balance < ₹300*

---

### 6. **Order Confirmation Notifications** ✅

```
✅ Order Confirmed
Your order #ORD-12345 has been confirmed and is being processed.
Total: ₹999.00
[View Order]
```

---

### 7. **Payment Notifications** 💳

```
✅ Payment Successful
Your payment of ₹999.00 has been received successfully.
Transaction ID: TXN-67890
```

```
❌ Payment Failed
Your payment of ₹999.00 could not be processed. Please try again.
[Retry Payment]
```

---

### 8. **Plan Activation Notifications** 🎉

```
🎉 Plan Activated
Your "Unlimited Max" plan has been activated successfully!
Valid until: November 30, 2025
[View Plan Details]
```

```
📅 Plan Scheduled
Your "Power Pack" plan will activate on November 15, 2025.
Current plan will continue until then.
```

---

### 9. **Promotional Notifications** 🎁

```
🎁 Special Renewal Offer
Renew your plan now and get 10% off on your next billing cycle!
Valid until: November 10, 2025
[Renew Now]
```

```
🎉 Festive Offer - 20% Off!
Get 20% discount on all plans during our festival sale!
Offer ends: November 15, 2025
[Browse Plans]
```

---

### 10. **System Announcements** 📢

```
📢 Scheduled Maintenance
System maintenance scheduled on Nov 5, 2025, 2:00 AM - 4:00 AM.
Services may be temporarily unavailable.
```

```
✨ New Feature Available
Check out our new AI-powered plan recommendation feature!
[Learn More]
```

---

### 11. **Addon Purchase Notifications** 🔌

```
✅ Addon Activated
Voice Booster (500 minutes) added to your plan.
Valid until: November 30, 2025
```

```
✅ Data Booster Added
Extra 5GB data has been added to your plan.
```

---

### 12. **Welcome & Onboarding Notifications** 👋

```
👋 Welcome to Mobile Plan Manager!
Thank you for signing up. Explore our plans and find the perfect fit for you.
[Browse Plans]
```

```
💡 Complete Your Profile
Add your address and payment details for a seamless experience.
[Update Profile]
```

---

### 13. **Auto-Renewal Notifications** 🔄

```
✅ Auto-Renewal Successful
Your plan has been automatically renewed for another 28 days.
Amount deducted: ₹599.00
```

```
⚠️ Auto-Renewal Failed
Your auto-renewal failed due to insufficient balance.
Please recharge to continue service.
[Recharge Now]
```

---

### 14. **Service Status Notifications** 🛠️

```
✅ Service Restored
Your service has been restored after payment.
Welcome back!
```

```
⚠️ Service Suspended
Your plan has expired. Renew now to restore service.
[Renew Plan]
```

---

## 📊 Complete List Summary

### **ALERTS (Real-time Dashboard Warnings)**
| Type | Levels | Count |
|------|--------|-------|
| Data Usage | Info, Warning, Critical | 3 variations |
| Voice Minutes | Warning, Critical | 2 variations |
| SMS Usage | Warning, Critical | 2 variations |
| **Total Alert Types** | | **7 variations** |

### **NOTIFICATIONS (Bell Icon Messages)**
| Category | Type | Count |
|----------|------|-------|
| **Usage Alerts** | Data, Voice, SMS | 6 types |
| **Account Status** | Plan Expiry, Balance, Service Status | 6 types |
| **Transactions** | Orders, Payments, Addons | 5 types |
| **Marketing** | Promotions, Offers | 2 types |
| **System** | Announcements, Maintenance | 2 types |
| **Onboarding** | Welcome, Profile Setup | 2 types |
| **Auto-Renewal** | Success, Failed | 2 types |
| **Total Notification Types** | | **25+ types** |

---

## 🎨 Notification Categories

### **Real-Time Dynamic Notifications** (Generated on-the-fly)
1. ✅ Plan Expiry Warnings
2. ✅ Data Usage Alerts (75%, 90%)
3. ✅ Voice Usage Alerts (75%, 90%)
4. ✅ SMS Usage Alerts (75%, 90%)
5. ✅ Low Balance Warnings

### **Stored Notifications** (Saved in Database)
1. ✅ Order Confirmations
2. ✅ Payment Success/Failure
3. ✅ Plan Activations
4. ✅ Scheduled Plan Activations
5. ✅ Addon Purchases
6. ✅ Promotional Offers
7. ✅ System Announcements
8. ✅ Welcome Messages
9. ✅ Auto-Renewal Status
10. ✅ Service Status Changes

---

## 🔔 Notification Priorities

### **Critical (Red) 🔴**
- Data usage ≥ 90%
- Voice minutes ≥ 90%
- SMS ≥ 90%
- Plan expired
- Plan expires in ≤ 1 day
- Payment failed
- Service suspended

### **Warning (Orange/Yellow) ⚠️**
- Data usage ≥ 75%
- Voice minutes ≥ 75%
- SMS ≥ 75%
- Plan expires in ≤ 7 days
- Low balance (< ₹300)
- Auto-renewal failed

### **Info (Blue) ℹ️**
- Data usage ≥ 50%
- Order confirmations
- System announcements
- New features

### **Success (Green) ✅**
- Payment successful
- Plan activated
- Addon added
- Order confirmed
- Auto-renewal successful

### **Promotional (Purple/Pink) 🎁**
- Special offers
- Festive discounts
- Renewal offers
- Referral bonuses

---

## 🎯 Action Buttons in Notifications

Each notification includes relevant action buttons:

| Notification Type | Action Buttons |
|-------------------|----------------|
| Data/Voice/SMS Alert | "View Usage", "Upgrade Plan", "Add Addon" |
| Plan Expiry | "Renew Now" |
| Low Balance | "Recharge" |
| Order Confirmation | "View Order" |
| Payment Failed | "Retry Payment" |
| Promotional Offer | "Browse Plans", "Renew Now" |
| Welcome Message | "Browse Plans", "Complete Profile" |
| Maintenance | "Learn More" |
| Service Suspended | "Renew Plan", "Recharge" |

---

## 📱 How They Appear

### **Alerts on Dashboard**
```
┌──────────────────────────────────────────────────┐
│ 📊 Active Alerts (3)                             │
├──────────────────────────────────────────────────┤
│ 🔴 Critical: Data Limit Almost Reached           │
│ You've used 92.3% (11.08GB of 12GB)              │
│ [Upgrade Plan]                                   │
├──────────────────────────────────────────────────┤
│ ⚠️ Voice Minutes Running Low                     │
│ You've used 77.0% (385 of 500 minutes)           │
│ [Add Voice Booster]                              │
├──────────────────────────────────────────────────┤
│ ⚠️ Plan Expiring Soon                            │
│ Your plan expires in 5 days                      │
│ [Renew Now]                                      │
└──────────────────────────────────────────────────┘
```

### **Notifications in Bell Icon**
```
┌──────────────────────────────────────────────────┐
│  🔔 Notifications (8)          [Mark All Read]   │
├──────────────────────────────────────────────────┤
│ 🔴 Critical: Data Limit Reached           [✕]    │
│ You've used 92.3% of your data!                  │
│ 2 minutes ago                                    │
├──────────────────────────────────────────────────┤
│ ⚠️ Voice Minutes Running Low              [✕]    │
│ You've used 77.2% (386 of 500 minutes).          │
│ 5 minutes ago                                    │
├──────────────────────────────────────────────────┤
│ 🎁 Special Renewal Offer                  [✕]    │
│ Renew now and get 10% off!                       │
│ Today, 9:30 AM                                   │
├──────────────────────────────────────────────────┤
│ ✅ Order Confirmed                         [✕]    │
│ Your order #ORD-12345 has been confirmed.        │
│ Yesterday, 3:45 PM                               │
└──────────────────────────────────────────────────┘
```

---

## 🎁 Special Features

### **Smart Filtering**
- Don't show "Low Balance" notification if balance is now above threshold
- Don't repeat dismissed notifications until new threshold crossed
- Hide expired promotional offers

### **Time-Based Display**
- "Just now" (< 1 minute)
- "5 minutes ago"
- "Today, 2:30 PM"
- "Yesterday"
- "Nov 1, 2025"

### **Badge Count**
```
🔔 5  ← Shows count of unread notifications
```

### **Notification Grouping**
- Critical alerts at top
- Warnings next
- Info/Success messages
- Promotional offers at bottom

---

This comprehensive system ensures users are always informed about their account status, usage, transactions, and special offers! 🎉
