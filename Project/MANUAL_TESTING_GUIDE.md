# 🧪 Manual Testing Guide - Auto-Renewal Feature

## 📝 Your Test User Credentials

```
📧 Email: test.renewal@example.com
🔑 Password: test123
💰 Starting Balance: ₹5000
📱 Current Plan: Business Plus (₹499/month)
⏰ Plan Expires: Tomorrow (~23 hours)
```

---

## 🎯 Step-by-Step Manual Testing

### STEP 1: Login with Test User

1. Open your browser: `http://localhost:3000/login`

2. Enter credentials:
   - Email: `test.renewal@example.com`
   - Password: `test123`

3. Click "Login"

✅ **Expected:** You should be logged in and see the dashboard

---

### STEP 2: Check Dashboard (Initial State)

Go to Dashboard and note down:
- ✍️ Current balance: **₹5000**
- ✍️ Plan: **Business Plus**
- ✍️ Expiry date: **Should show "1 day" or similar**

---

### STEP 3: Go to Plan Renewal Page

1. Click on **"Plan Renewal"** in the navigation menu

2. You should see:
   - Your current plan: **Business Plus**
   - Plan details (20GB data, 1000 mins voice, 500 SMS)
   - Price: **₹499**
   - Auto-Renewal toggle switch (currently OFF)

---

### STEP 4: Enable Auto-Renewal

1. **Toggle the "Auto-Renewal" switch to ON** 🔁

2. **Check what happens:**
   ✅ Green confirmation box should appear saying:
   ```
   ✅ Auto-renewal enabled
   Your plan will be automatically renewed 1 day before 
   expiry using your preferred payment method.
   ```

3. **Click "Renew Now" button**

4. **Expected:**
   - Alert: "Business Plus has been added to your cart for renewal!"
   - You'll be redirected to Cart page

---

### STEP 5: Complete Checkout

1. On the Cart page, you should see:
   - Business Plus plan (₹499)
   - Total: ₹499

2. **Click "Checkout" button**

3. **Expected:**
   - Order processed successfully
   - You'll be redirected to Dashboard or Orders page

---

### STEP 6: Verify Auto-Renewal is Enabled in Database

Open a command prompt and run:

```bash
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
python test_auto_renewal.py --check
```

**Expected Output:**
```
🔄 Auto-Renewal: ✅ ENABLED
📋 Auto-Renew Plan ID: 4
```

---

### STEP 7: Check Your Balance

Go back to Dashboard:
- Balance should now be: **₹4501** (₹5000 - ₹499)
- Plan expiry should be updated (30 days from now)

---

### STEP 8: Check Notifications

1. Click on **"Notifications"** (bell icon 🔔)

2. You should see notifications like:
   - "✅ Order Placed Successfully"
   - "Plan activated successfully"

---

### STEP 9: Verify in Database (Optional)

To double-check the database settings:

```bash
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
sqlite3 mobile_plan_app.db
```

Then run these SQL queries:

```sql
-- Check auto-renewal is enabled
SELECT email, auto_renew, auto_renew_plan_id, plan_expiry_date, account_balance 
FROM users 
WHERE email = 'test.renewal@example.com';

-- Expected:
-- auto_renew = 1 (enabled)
-- auto_renew_plan_id = 4
-- account_balance = 4501.0

-- Check recent orders
SELECT id, total_amount, status, created_at 
FROM orders 
WHERE user_id = (SELECT id FROM users WHERE email = 'test.renewal@example.com')
ORDER BY created_at DESC 
LIMIT 1;

-- Expected: One order with amount = 499.0, status = 'completed'

-- Exit SQLite
.exit
```

---

### STEP 10: Test Auto-Renewal Will Work (Simulate Future)

To verify the auto-renewal will actually work when plan expires:

```bash
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
python test_auto_renewal.py --trigger
```

This manually triggers the auto-renewal process (simulates what the background worker does).

**Expected Output:**
```
🔄 Triggering manual auto-renewal...
👤 User: test.renewal@example.com
💰 Current Balance: ₹4501.00
✅ Balance sufficient: ₹4501.00 >= ₹499.00
📦 Renewing: Business Plus
✅ Order created
✅ Order item created
💳 Payment deducted: ₹499.00
💰 New balance: ₹4002.00
📱 Plan updated
⏰ New expiry: December 3, 2025
📬 Success notification sent

✅ AUTO-RENEWAL COMPLETED SUCCESSFULLY!
```

---

### STEP 11: Verify Renewal Results

After triggering renewal, check:

#### A. In Dashboard:
- Balance: **₹4002** (was ₹4501, deducted another ₹499)
- Plan expiry: **Extended by 30 days**
- Data/Voice/SMS: **Reset to full amounts**

#### B. In Notifications:
New notification should appear:
```
✅ Auto-Renewal Successful
Your Business Plus plan has been automatically renewed 
for ₹499. New expiry: December 3, 2025
```

#### C. In Orders:
New order should appear with:
- Amount: ₹499
- Status: completed
- Recent timestamp

#### D. Check via command:
```bash
python test_auto_renewal.py --verify
```

---

## 🎯 Quick Verification Checklist

After completing all steps, verify:

- [ ] Auto-renewal toggle works in UI
- [ ] Green confirmation appears when enabled
- [ ] "Renew Now" adds to cart
- [ ] Checkout completes successfully
- [ ] Database shows `auto_renew = 1`
- [ ] Manual trigger processes renewal
- [ ] Balance deducted correctly (₹5000 → ₹4501 → ₹4002)
- [ ] Plan expiry extended by 30 days
- [ ] Success notification sent
- [ ] New order created

---

## 🔍 Where to Look for Each Feature

| Feature | Where to Check |
|---------|----------------|
| **Auto-Renewal Toggle** | Plan Renewal page |
| **Balance Updates** | Dashboard → Account Balance |
| **Plan Expiry** | Dashboard → Plan Details |
| **Notifications** | Bell icon (🔔) → Notifications |
| **Orders** | Orders page → Order History |
| **Database Status** | Command: `python test_auto_renewal.py --check` |

---

## 🐛 Common Issues & Fixes

### Issue: Auto-renewal toggle doesn't appear
**Fix:** Hard refresh browser (Ctrl + Shift + R)

### Issue: "Renew Now" button doesn't work
**Fix:** Check browser console (F12) for errors

### Issue: Balance not deducting
**Fix:** Make sure you completed checkout, not just added to cart

### Issue: No notification after renewal
**Fix:** 
1. Check Notifications page
2. Run: `python test_auto_renewal.py --verify`
3. Check database notifications table

### Issue: Want to test renewal again
**Fix:** Reset expiry date:
```bash
cd c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app
python
```
```python
import sqlite3
from datetime import datetime, timedelta
conn = sqlite3.connect('mobile_plan_app.db')
cursor = conn.cursor()
expiry = (datetime.now() + timedelta(hours=23)).strftime('%Y-%m-%d %H:%M:%S')
cursor.execute("UPDATE users SET plan_expiry_date = ? WHERE email = 'test.renewal@example.com'", (expiry,))
cursor.execute("UPDATE users SET account_balance = 5000.0 WHERE email = 'test.renewal@example.com'")
conn.commit()
conn.close()
print("✅ Reset complete!")
```

---

## 📊 Expected Flow Diagram

```
START
  │
  ├─► Login (test.renewal@example.com)
  │
  ├─► Dashboard (Check initial balance: ₹5000)
  │
  ├─► Plan Renewal Page
  │
  ├─► Toggle Auto-Renewal ON
  │     └─► Green box appears ✅
  │
  ├─► Click "Renew Now"
  │     └─► Added to cart
  │
  ├─► Cart Page (Shows plan ₹499)
  │
  ├─► Click "Checkout"
  │     └─► Order created
  │     └─► Balance: ₹5000 → ₹4501
  │     └─► auto_renew = 1 saved
  │
  ├─► Verify Database
  │     └─► Run: python test_auto_renewal.py --check
  │     └─► Shows: Auto-Renewal ✅ ENABLED
  │
  ├─► Trigger Manual Renewal (simulate future)
  │     └─► Run: python test_auto_renewal.py --trigger
  │     └─► Balance: ₹4501 → ₹4002
  │     └─► Expiry extended +30 days
  │     └─► Notification sent
  │
  └─► Verify Results
        ├─► Dashboard: Balance ₹4002 ✅
        ├─► Notifications: Success message ✅
        ├─► Orders: New order ₹499 ✅
        └─► Expiry: Extended ✅

SUCCESS! 🎉
```

---

## 💡 Pro Tips

1. **Keep Developer Console Open** (F12) to see any errors
2. **Check Notifications Page** after each major action
3. **Use `--check` command** frequently to verify database state
4. **Take screenshots** at each step if needed for documentation
5. **Test multiple times** - reset balance and expiry to test again

---

## ✅ Final Verification Commands

Run these to see complete status:

```bash
# Check current user status
python test_auto_renewal.py --check

# Manually trigger renewal (tests the auto-renewal logic)
python test_auto_renewal.py --trigger

# Verify everything worked
python test_auto_renewal.py --verify
```

---

## 🎓 What You're Testing

1. ✅ **UI Integration** - Toggle works, button works
2. ✅ **Database Updates** - auto_renew flag saves
3. ✅ **Payment Processing** - Balance deducts correctly
4. ✅ **Plan Renewal** - Expiry extends properly
5. ✅ **Notifications** - Users are informed
6. ✅ **Order Creation** - Order history updates
7. ✅ **Auto-Renewal Logic** - Background process works

---

## 🚀 Ready to Start?

1. Make sure both servers are running:
   - Backend: `http://127.0.0.1:8000`
   - Frontend: `http://localhost:3000`

2. Open browser: `http://localhost:3000/login`

3. Login: `test.renewal@example.com` / `test123`

4. Follow the steps above!

Good luck! 🎉
