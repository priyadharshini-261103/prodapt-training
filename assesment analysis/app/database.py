# app/database.py
import os
import logging
import uuid
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Column,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import sessionmaker, relationship, DeclarativeBase

# -----------------------------------------------------
# Logging Setup
# -----------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

# -----------------------------------------------------
# Database Configuration
# -----------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./assessment_db.sqlite3")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# -----------------------------------------------------
# Declarative Base
# -----------------------------------------------------
class Base(DeclarativeBase):
    pass


# -----------------------------------------------------
# ORM Models
# -----------------------------------------------------
class CandidateORM(Base):
    __tablename__ = "candidates"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, index=True)
    college = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    responses = relationship("ResponseORM", back_populates="candidate", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Candidate(id={self.id}, name={self.name}, college={self.college})>"


class AssessmentORM(Base):
    __tablename__ = "assessments"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False, index=True)
    date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    responses = relationship("ResponseORM", back_populates="assessment", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Assessment(id={self.id}, title={self.title}, date={self.date})>"


class ResponseORM(Base):
    __tablename__ = "responses"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    candidate_id = Column(String, ForeignKey("candidates.id"), nullable=False)
    assessment_id = Column(String, ForeignKey("assessments.id"), nullable=False)

    section = Column(String, nullable=False, index=True)
    topic = Column(String, nullable=False, index=True)
    question = Column(String, nullable=False)
    correct = Column(Boolean, nullable=False)
    time_spent = Column(Float, nullable=False)
    difficulty = Column(String, nullable=False, index=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("CandidateORM", back_populates="responses")
    assessment = relationship("AssessmentORM", back_populates="responses")

    def __repr__(self) -> str:
        return (
            f"<Response(id={self.id}, candidate={self.candidate_id}, "
            f"assessment={self.assessment_id}, correct={self.correct})>"
        )


# -----------------------------------------------------
# Indexes
# -----------------------------------------------------
Index("idx_responses_candidate_assessment", ResponseORM.candidate_id, ResponseORM.assessment_id)
Index("idx_responses_topic_difficulty", ResponseORM.topic, ResponseORM.difficulty)
Index("idx_responses_assessment_section", ResponseORM.assessment_id, ResponseORM.section)
Index("idx_responses_assessment_topic", ResponseORM.assessment_id, ResponseORM.topic)


# -----------------------------------------------------
# Database Utilities
# -----------------------------------------------------
def init_db() -> None:
    """Initialize database tables."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.exception("❌ Failed to initialize database")
        raise


def get_db():
    """Provide a transactional scope around a series of operations (for FastAPI)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
