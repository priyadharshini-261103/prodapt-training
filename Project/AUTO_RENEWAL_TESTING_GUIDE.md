# 🧪 Auto-Renewal Testing Guide

## 🎯 Quick Start

A test user has been created with a plan expiring in ~23 hours!

---

## 📝 Test User Credentials

```
📧 Email: test.renewal@example.com
🔑 Password: test123
💰 Balance: ₹5000.00
📱 Plan: Business Plus (₹499)
⏰ Expires: In ~23 hours
```

---

## 🔬 Testing Steps

### Option 1: Full UI Test (Recommended)

1. **Login to the app:**
   ```
   http://localhost:3000/login
   Email: test.renewal@example.com
   Password: test123
   ```

2. **Go to Plan Renewal page**
   - You'll see "Business Plus" plan expiring soon

3. **Enable Auto-Renewal:**
   - Toggle the "Auto-Renewal" switch ON 🔁
   - Green confirmation box appears
   - Click "Renew Now" button

4. **Complete Checkout:**
   - Go to Cart
   - Click "Checkout"
   - Auto-renewal is now enabled in database!

5. **Verify it's enabled:**
   ```bash
   cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
   python test_auto_renewal.py --check
   ```

6. **Manually trigger renewal (for testing):**
   ```bash
   python test_auto_renewal.py --trigger
   ```

7. **Check results:**
   ```bash
   python test_auto_renewal.py --verify
   ```

---

### Option 2: Quick Command-Line Test

If you want to skip the UI and test directly:

```bash
# Go to backend directory
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app

# 1. Check user status
python test_auto_renewal.py --check

# 2. Enable auto-renewal (simulates UI action)
python test_auto_renewal.py --enable

# 3. Manually trigger renewal
python test_auto_renewal.py --trigger

# 4. Verify renewal worked
python test_auto_renewal.py --verify
```

---

## 📊 Available Commands

| Command | Description |
|---------|-------------|
| `python test_auto_renewal.py` | Create test user with expiring plan |
| `python test_auto_renewal.py --check` | Check current user status |
| `python test_auto_renewal.py --enable` | Enable auto-renewal (bypass UI) |
| `python test_auto_renewal.py --trigger` | Manually trigger renewal NOW |
| `python test_auto_renewal.py --verify` | Verify renewal results |

---

## ✅ What to Verify

After triggering renewal, check:

1. **Plan expiry updated** ✅
   - Should be ~30 days from now

2. **Balance deducted** ✅
   - Should go from ₹5000 → ₹4501

3. **Order created** ✅
   - New order with status "completed"

4. **Notification sent** ✅
   - "✅ Auto-Renewal Successful" notification

5. **Data/Voice/SMS reset** ✅
   - Fresh limits for new billing cycle

---

## 🔍 Checking Results in UI

1. **Login** with test user
2. **Dashboard** should show:
   - Updated expiry date
   - New balance (₹4501)
   - Fresh data/voice/SMS limits

3. **Notifications** page should show:
   - "✅ Auto-Renewal Successful" notification

4. **Orders** page should show:
   - New order for ₹499

---

## 🐛 Troubleshooting

### Auto-renewal not enabled?
```bash
# Check status
python test_auto_renewal.py --check

# If shows "DISABLED", enable it:
python test_auto_renewal.py --enable
```

### Not seeing renewal?
```bash
# Manually trigger it (don't wait for background worker)
python test_auto_renewal.py --trigger
```

### Want to test again?
```bash
# Reset expiry to tomorrow
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
python
>>> import sqlite3
>>> from datetime import datetime, timedelta
>>> conn = sqlite3.connect('mobile_plan_app.db')
>>> cursor = conn.cursor()
>>> expiry = (datetime.now() + timedelta(hours=23)).strftime('%Y-%m-%d %H:%M:%S')
>>> cursor.execute("UPDATE users SET plan_expiry_date = ? WHERE email = 'test.renewal@example.com'", (expiry,))
>>> conn.commit()
>>> conn.close()
```

---

## 🎬 Expected Flow

```
User                          System
  │                              │
  ├─ Login ──────────────────────┤
  │                              │
  ├─ Go to Plan Renewal ─────────┤
  │                              │
  ├─ Toggle Auto-Renewal ON ─────┤
  │                              │
  ├─ Click "Renew Now" ──────────┤
  │                              │
  ├─ Checkout ───────────────────┤
  │                          ✅ auto_renew=1 saved
  │                              │
  │                   [23 hours pass...]
  │                              │
  │                   🤖 Background Worker Runs
  │                              │
  │                          ✅ Finds expiring plan
  │                          ✅ Checks balance
  │                          ✅ Creates order
  │                          ✅ Charges ₹499
  │                          ✅ Updates expiry
  │                          ✅ Sends notification
  │                              │
  ├─ Check Dashboard ────────────┤
  │                          Shows renewed plan!
  │                              │
```

---

## 💡 Tips

- **Background worker** runs every hour automatically
- Use `--trigger` to test immediately without waiting
- Check console logs for worker activity
- Test user has ₹5000 balance (enough for 10 renewals!)
- Plan expires in 23 hours (perfect for testing)

---

## 🎯 Success Criteria

✅ User can enable auto-renewal in UI  
✅ Auto-renewal setting is saved in database  
✅ Background worker detects expiring plan  
✅ Payment is processed automatically  
✅ Plan expiry is extended by 30 days  
✅ User receives success notification  
✅ Balance is deducted correctly  
✅ Service continues without interruption  

---

## 📞 Quick Test Now!

```bash
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
python test_auto_renewal.py --enable
python test_auto_renewal.py --trigger
python test_auto_renewal.py --verify
```

Done! 🎉
