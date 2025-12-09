# app/models.py
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from uuid import UUID


# =====================================================
# Core Domain Models
# =====================================================
class Candidate(BaseModel):
    """Represents a student/candidate who takes assessments."""
    id: Optional[UUID] = None
    name: str = Field(..., min_length=1, description="Full name of the candidate")
    college: str = Field(..., min_length=1, description="College name")

    class Config:
        orm_mode = True


class Assessment(BaseModel):
    """Represents an assessment event."""
    id: Optional[UUID] = None
    title: str = Field(..., min_length=1, description="Title of the assessment")
    date: datetime
    candidates: List[Candidate] = Field(default_factory=list, description="Enrolled candidates")

    class Config:
        orm_mode = True


class Response(BaseModel):
    """Represents a student's response to a specific question."""
    id: Optional[UUID] = None
    candidate_id: UUID
    assessment_id: UUID
    section: str = Field(..., min_length=1)
    topic: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)
    correct: bool
    time_spent: float = Field(..., ge=0, description="Time spent in seconds")
    difficulty: str

    class Config:
        orm_mode = True


# =====================================================
# Seed Configuration
# =====================================================
class SeedConfig(BaseModel):
    """Configuration for seeding demo/test data."""
    colleges: List[str]
    num_candidates: int = Field(..., ge=1)
    num_assessments: int = Field(..., ge=1)


# =====================================================
# Report Models
# =====================================================
class AssessmentReport(BaseModel):
    """Aggregated analytics for a single assessment."""
    assessment_id: Optional[UUID]
    assessment: str
    date: str
    overall_metrics: Dict[str, Any]
    question_analysis: Dict[str, Any]
    section_analysis: Dict[str, Any]
    skill_gaps: Dict[str, Any]
    trend_analysis: List[Dict[str, Any]] = Field(default_factory=list)
    executive_summary: Optional[str] = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)


class StudentReport(BaseModel):
    """Personalized report for an individual student."""
    student_id: Optional[UUID]
    student: str
    college: str
    section_scores: Dict[str, float]
    topic_scores: Dict[str, float]
    section_time_spent_avg: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    assessments: Dict[str, Any]
    executive_summary: Optional[str] = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CollegeReport(BaseModel):
    """Aggregated performance analytics for a college."""
    college: str
    num_students: int
    avg_score: float
    max_score: float
    min_score: float
    section_analysis: Dict[str, Any] = Field(default_factory=dict)
    topic_analysis: Dict[str, Any] = Field(default_factory=dict)
    skill_gaps: Dict[str, Any] = Field(default_factory=dict)
    trend_analysis: List[Dict[str, Any]] = Field(default_factory=list)
    executive_summary: Optional[str] = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)
