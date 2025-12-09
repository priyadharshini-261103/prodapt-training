"""
Simple server starter script to avoid subprocess issues
"""
import sys
import os

# Add the parent directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import uvicorn
import uvicorn

if __name__ == "__main__":
    # Initialize database first
    from app.database import init_database
    print("Initializing database...")
    init_database()
    print("Database initialized successfully!")
    
    # Start uvicorn server
    print("Starting FastAPI server...")
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=[current_dir]
    )
