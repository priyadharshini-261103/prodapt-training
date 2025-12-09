# 🚀 Quick Reference Guide - Mobile Plan Management System

## 📋 Quick Commands

### Start Application
```bash
# Windows
start-app.bat

# Manual
cd mobile_plan_app && python working_server.py
cd mobile-plan-frontend && npm start
```

### Install Dependencies
```bash
# Backend
cd mobile_plan_app
pip install -r requirements.txt

# Frontend
cd mobile-plan-frontend
npm install
```

---

## 🔑 Demo Credentials

```
Email:    demo@example.com
Password: demo123
Balance:  ₹1500
Plan:     Data Booster (10GB, 30 days)
```

---

## 🌐 URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

---

## 📂 Important Files

### Backend
```
mobile_plan_app/
├── working_server.py          # Main server (fully functional)
├── requirements.txt           # Python dependencies
├── .env.example              # Configuration template
└── app/
    ├── main.py               # Modular app entry
    ├── config.py             # Settings
    ├── database.py           # DB schema & init
    ├── api/                  # API routers
    │   ├── auth.py          # ✅ Complete
    │   ├── plans.py         # 🔄 Basic
    │   ├── cart.py          # 🔄 Needs work
    │   ├── orders.py        # 🔄 Needs work
    │   ├── dashboard.py     # 🔄 Needs work
    │   ├── notifications.py # 🔄 Needs work
    │   ├── profile.py       # 🔄 Needs work
    │   └── ai.py            # 🔄 Basic
    └── utils/
        ├── auth.py           # ✅ JWT utilities
        ├── otp.py            # ✅ OTP system
        ├── notifications.py  # ✅ Notification system
        ├── payment.py        # ✅ Payment gateway
        └── ai_utils.py       # ✅ AI features
```

### Frontend
```
mobile-plan-frontend/
├── package.json
├── src/
    ├── pages/
    │   ├── Login.jsx             # ✅ Working
    │   ├── Register.jsx          # ✅ Working
    │   ├── Dashboard.jsx         # ✅ Working
    │   ├── BrowsePlans.jsx       # ✅ Working
    │   ├── Cart.jsx              # ✅ Working
    │   ├── Checkout.jsx          # ✅ Working
    │   └── ... (more pages)
    ├── components/
    │   ├── Navigation.jsx        # ✅ Working
    │   └── ... (more components)
    └── api/
        └── api.js                # API configuration
```

---

## 🔧 Common Tasks

### 1. Add a New User
```python
# Via API
POST /api/auth/register
{
  "email": "user@example.com",
  "full_name": "John Doe",
  "phone": "1234567890",
  "password": "secure123",
  "address": "123 Street"
}
```

### 2. Get All Plans
```python
# Via API
GET /plans

# Or in Python
from app.database import get_db_connection
with get_db_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM plans")
    plans = cursor.fetchall()
```

### 3. Send OTP
```python
# Via API
POST /api/auth/send-otp
{
  "email": "user@example.com",
  "otp_type": "verification"
}

# Or in Python
from app.utils.otp import create_otp, send_otp_email
otp_data = create_otp(email="user@example.com")
send_otp_email(email, otp_data['otp_code'])
```

### 4. Process Payment
```python
# Via API
POST /api/orders
{
  "order_items": [...],
  "payment_method": "account_balance",
  "total_amount": 299.0
}

# Or in Python
from app.utils.payment import PaymentGateway
result = PaymentGateway.process_payment(
    amount=299.0,
    payment_method="account_balance",
    user_id=1,
    order_id="ORD123"
)
```

### 5. Send Notification
```python
# Via Python
from app.utils.notifications import create_notification
create_notification(
    user_id=1,
    title="Plan Activated",
    message="Your plan is now active!",
    notification_type="success"
)
```

---

## 🐛 Troubleshooting

### Issue: Backend won't start
```bash
# Check Python version
python --version  # Should be 3.8+

# Install dependencies
pip install -r requirements.txt

# Check database file
# mobile_plan_app.db should be created automatically
```

### Issue: Frontend won't start
```bash
# Check Node version
node --version  # Should be 16+

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Or use
npm cache clean --force
npm install
```

### Issue: CORS errors
```python
# In working_server.py, ensure:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Issue: Authentication fails
```bash
# Check JWT secret key
# In config.py or .env:
SECRET_KEY=your-secret-key-here

# Test login:
POST /api/auth/login
{
  "email": "demo@example.com",
  "password": "demo123"
}
```

### Issue: Database errors
```bash
# Backup current database
copy mobile_plan_app.db mobile_plan_app_backup.db

# Delete and recreate
del mobile_plan_app.db
python working_server.py  # Will recreate with demo data
```

---

## 📊 Database Quick Reference

### Tables Overview
```sql
-- Users
SELECT * FROM users;

-- Plans
SELECT * FROM plans WHERE category = 'prepaid';

-- Cart
SELECT * FROM cart_items WHERE user_id = 1;

-- Orders
SELECT * FROM orders WHERE user_id = 1;

-- Notifications
SELECT * FROM notifications WHERE user_id = 1 AND read_status = 0;
```

### Common Queries
```sql
-- Get user with plan details
SELECT u.*, p.name as plan_name, p.price 
FROM users u 
LEFT JOIN plans p ON u.plan_id = p.id 
WHERE u.id = 1;

-- Get order history
SELECT o.*, SUM(oi.price) as total
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
WHERE o.user_id = 1
GROUP BY o.id;

-- Get usage percentage
SELECT 
    email,
    (data_used_gb / data_total_gb * 100) as data_usage_percent,
    (voice_used_minutes / voice_total_minutes * 100) as voice_usage_percent
FROM users
WHERE id = 1;
```

---

## 🎯 API Endpoints Quick Reference

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | User login |
| POST | `/api/auth/send-otp` | Send OTP |
| POST | `/api/auth/verify-otp` | Verify OTP |
| POST | `/api/auth/forgot-password` | Request password reset |
| POST | `/api/auth/reset-password` | Reset password |
| GET | `/api/auth/me` | Get current user |

### Plans
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/plans` | List all plans |
| GET | `/plans/{id}` | Get plan details |
| GET | `/compare/plans?plan_ids=1,2,3` | Compare plans |
| POST | `/plans/{id}/customize` | Customize plan |

### Cart
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/cart` | Get cart items |
| POST | `/cart` | Add to cart |
| DELETE | `/cart/{id}` | Remove from cart |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/orders` | Create order |
| GET | `/orders` | List orders |
| GET | `/orders/{id}` | Get order details |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/summary` | Dashboard summary |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/notifications/` | List notifications |
| POST | `/notifications/{id}/mark-read` | Mark as read |

---

## 🔐 Security Notes

### Password Hashing
✅ **Using bcrypt** (secure, industry standard)
```python
from app.database import hash_password, verify_password
hashed = hash_password("mypassword")
is_valid = verify_password("mypassword", hashed)
```

### JWT Tokens
```python
from app.utils.auth import create_access_token
token = create_access_token({"user_id": 1, "email": "user@example.com"})
```

### API Authentication
```javascript
// In frontend
axios.get('/api/endpoint', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
})
```

---

## 📝 Environment Variables

Create `.env` file:
```env
DEBUG=True
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=sqlite:///./mobile_plan_app.db
OPENAI_API_KEY=your-key-here  # Optional
```

---

## 🚀 Deployment Checklist

- [ ] Change SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Configure production database
- [ ] Set up real email service
- [ ] Set up real SMS service
- [ ] Configure payment gateway
- [ ] Enable HTTPS
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Security audit
- [ ] Performance testing

---

## 📞 Support

### Documentation
- README.md - Full documentation
- PROJECT_STATUS.md - Project status
- COMPLETION_GUIDE.md - How to complete
- AUDIT_SUMMARY.md - What was done

### Testing
- Use demo credentials
- Check API docs at /docs
- Review console logs
- Test each user journey

---

**Last Updated**: October 31, 2025
**Version**: 1.0.0
