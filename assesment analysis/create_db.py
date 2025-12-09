# create_db.py
import logging
from app.database import init_db

# -----------------------------------------------------
# Logging Setup
# -----------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

# -----------------------------------------------------
# Create DB Tables
# -----------------------------------------------------
if __name__ == "__main__":
    try:
        init_db()
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.exception("❌ Failed to create database tables")
