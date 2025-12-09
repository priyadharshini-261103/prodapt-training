from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, plans, cart, orders, dashboard, notifications, profile, ai, support
from app.database import init_database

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

# Include routers - Note: routers already have /api prefix
app.include_router(auth.router)
app.include_router(plans.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(dashboard.router)
app.include_router(notifications.router)
app.include_router(profile.router)
app.include_router(ai.router)
app.include_router(support.router)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_database()

@app.get("/")
async def root():
    return {"message": "Mobile Plan API is running!", "version": "1.0.0"}

# Legacy endpoints for frontend compatibility
@app.get("/plans")
async def legacy_plans():
    from app.api.plans import PLANS
    return [plan.dict() for plan in PLANS]

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Mobile Plan Backend Server...")
    print("📱 Server available at: http://127.0.0.1:8000")
    print("📖 API docs at: http://127.0.0.1:8000/docs")
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
