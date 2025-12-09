"""
Main FastAPI application
Mobile Plan Management System
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_database

# Import API routers
from app.api import auth, plans, cart, orders, dashboard, notifications, profile, ai, support

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Complete Mobile Plan Management System with AI-powered recommendations",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router)
app.include_router(plans.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(dashboard.router)
app.include_router(notifications.router)
app.include_router(profile.router)
app.include_router(ai.router)
app.include_router(support.router)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📚 API Documentation: http://localhost:8000/docs")
    print(f"🔧 Debug Mode: {settings.DEBUG}")
    init_database()

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Mobile Plan Management System API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "database": "connected"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
