# Mobile Plan Application

A simple mobile plan management system with FastAPI backend.

## Project Structure

```
mobile_plan_app/
├── working_server.py      # Main FastAPI backend server
├── mobile_plan_app.db     # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
├── start_backend.bat      # Windows batch file to start server
└── README.md             # This file
```

## Quick Start

### Option 1: Using Batch File (Windows)
```bash
# Double-click start_backend.bat or run in terminal:
start_backend.bat
```

### Option 2: Manual Start
```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python working_server.py
```

## API Access

- **Backend Server**: http://127.0.0.1:8000
- **API Documentation**: http://127.0.0.1:8000/docs
- **Demo Token**: `demo_token` (use in Authorization header)

## Features

✅ **Plan Management**: Browse and purchase mobile plans  
✅ **Cart System**: Add plans to cart and checkout  
✅ **Order History**: View all past orders  
✅ **Plan Renewal**: Renew existing plans  
✅ **Usage Alerts**: Get notifications about data usage  
✅ **Dashboard**: View account summary and statistics  

## Database

- Uses SQLite database (`mobile_plan_app.db`)
- Auto-creates tables on first run
- Includes demo user with sample data

## Available Plans

1. **Starter Pack** - ₹149 (1GB, 28 days)
2. **Family Pack** - ₹399 (6GB, 30 days)  
3. **Unlimited Pro** - ₹599 (25GB, 30 days)
4. **Data Booster** - ₹299 (10GB, 30 days)
5. **Senior Citizen** - ₹199 (2GB, 30 days)

## Demo User

- **Email**: demo@example.com
- **Token**: demo_token  
- **Balance**: ₹1500
- **Current Plan**: Data Booster

---

*Clean, simple, and functional mobile plan management system.*
