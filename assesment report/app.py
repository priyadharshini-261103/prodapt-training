from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict
import random
import statistics
import uuid
from datetime import datetime, timedelta

app = FastAPI(
    title="Assessment Analytics Service",
    version="2.2.1",
    description="Generates assessment, student, and college-level analytics reports with insights and executive summaries"
)

# -----------------------------
# Data Models
# -----------------------------
class Candidate(BaseModel):
    id: str
    name: str
    college: str

class Assessment(BaseModel):
    id: str
    title: str
    date: datetime
    candidates: List[str]

class Response(BaseModel):
    candidate_id: str
    assessment_id: str
    section: str
    topic: str
    question: str
    correct: bool
    time_spent: float  # seconds
    difficulty: str

class SeedConfig(BaseModel):
    colleges: List[str]
    num_candidates: int
    num_assessments: int

# -----------------------------
# In-Memory Storage
# -----------------------------
candidates: Dict[str, Candidate] = {}
assessments: Dict[str, Assessment] = {}
responses: List[Response] = []

# -----------------------------
# Seed Demo Data
# -----------------------------
@app.post("/seed")
def seed_data(config: SeedConfig):
    global candidates, assessments, responses
    candidates.clear()
    assessments.clear()
    responses.clear()

    # Generate candidates
    for i in range(config.num_candidates):
        cid = str(uuid.uuid4())
        candidates[cid] = Candidate(
            id=cid,
            name=f"Student_{i+1}",
            college=random.choice(config.colleges)
        )

    # Generate assessments and responses
    for i in range(config.num_assessments):
        aid = str(uuid.uuid4())
        selected_candidates = random.sample(list(candidates.keys()), k=min(20, len(candidates)))
        assessments[aid] = Assessment(
            id=aid,
            title=f"Assessment_{i+1}",
            date=datetime.now() - timedelta(days=random.randint(0, 30)),
            candidates=selected_candidates
        )

        sections = ["Math", "Science", "English"]
        topics = {
            "Math": ["Algebra", "Geometry"],
            "Science": ["Physics", "Biology"],
            "English": ["Grammar", "Comprehension"]
        }
        difficulties = ["Easy", "Medium", "Hard"]

        for cid in selected_candidates:
            for section in sections:
                for topic in topics[section]:
                    for q in range(5):
                        responses.append(Response(
                            candidate_id=cid,
                            assessment_id=aid,
                            section=section,
                            topic=topic,
                            question=f"{topic}_Q{q+1}",
                            correct=random.choice([True, False]),
                            time_spent=random.uniform(20, 120),
                            difficulty=random.choice(difficulties)
                        ))

    return {
        "message": "Seeded demo data successfully",
        "candidates": len(candidates),
        "assessments": len(assessments)
    }

# -----------------------------
# List All Students
# -----------------------------
@app.get("/students")
def list_students():
    return [
        {"id": c.id, "name": c.name, "college": c.college}
        for c in candidates.values()
    ]

# -----------------------------
# List All Student IDs
# -----------------------------


# -----------------------------
# List All Assessments
# -----------------------------
@app.get("/assessments")
def list_assessments():
    return [
        {"id": a.id, "title": a.title, "date": str(a.date.date()), "num_candidates": len(a.candidates)}
        for a in assessments.values()
    ]

# -----------------------------
# Assessment Report
# -----------------------------
@app.get("/assessments/{assessment_id}/report")
def get_assessment_report(assessment_id: str, pass_mark: float = Query(0.5), past_n: int = Query(0)):
    if assessment_id not in assessments:
        raise HTTPException(status_code=404, detail="Assessment not found")

    assessment = assessments[assessment_id]
    relevant_responses = [r for r in responses if r.assessment_id == assessment_id]
    if not relevant_responses:
        raise HTTPException(status_code=404, detail="No responses for this assessment")

    candidate_ids = set(r.candidate_id for r in relevant_responses)
    scores = {cid: sum(1 for r in relevant_responses if r.candidate_id == cid and r.correct) for cid in candidate_ids}
    total_questions = len(relevant_responses) / len(candidate_ids)
    avg_score = statistics.mean(scores.values())
    pass_count = sum(1 for s in scores.values() if s >= total_questions * pass_mark)

    question_analysis = {
        q: {
            "correct_pct": sum(1 for r in relevant_responses if r.question == q and r.correct) / len(candidate_ids) * 100,
            "avg_time_spent": statistics.mean([r.time_spent for r in relevant_responses if r.question == q]),
            "intended_difficulty": random.choice(["Easy", "Medium", "Hard"])
        }
        for q in set(r.question for r in relevant_responses)
    }

    section_analysis = {
        sec: {
            "accuracy": sum(1 for r in relevant_responses if r.section == sec and r.correct) / sum(1 for r in relevant_responses if r.section == sec) * 100,
            "avg_time_spent": statistics.mean([r.time_spent for r in relevant_responses if r.section == sec])
        }
        for sec in set(r.section for r in relevant_responses)
    }

    weak_topics = {}
    for topic in set(r.topic for r in relevant_responses):
        topic_responses = [r for r in relevant_responses if r.topic == topic]
        accuracy = sum(1 for r in topic_responses if r.correct) / len(topic_responses) * 100
        if accuracy < 50:
            weak_topics[topic] = accuracy

    trend = []
    if past_n > 0:
        past_assessments = sorted(assessments.values(), key=lambda x: x.date, reverse=True)[:past_n+1]
        for a in past_assessments:
            past_responses = [r for r in responses if r.assessment_id == a.id]
            if not past_responses:
                continue
            cids = set(r.candidate_id for r in past_responses)
            sc = {cid: sum(1 for r in past_responses if r.candidate_id == cid and r.correct) for cid in cids}
            avg = statistics.mean(sc.values())
            trend.append({"assessment": a.title, "avg_score": avg})

    report = {
        "assessment": assessment.title,
        "date": str(assessment.date.date()),
        "overall_metrics": {
            "num_candidates": len(candidate_ids),
            "average_score": avg_score,
            "highest_score": max(scores.values()),
            "lowest_score": min(scores.values()),
            "pass_rate": pass_count / len(candidate_ids) * 100
        },
        "question_analysis": question_analysis,
        "section_analysis": section_analysis,
        "skill_gaps": weak_topics,
        "trend_analysis": trend,
        "executive_summary": (
            f"The assessment '{assessment.title}' had {len(candidate_ids)} candidates. "
            f"The average score was {avg_score:.2f}, with {pass_count / len(candidate_ids) * 100:.1f}% passing. "
            f"Strong sections: {[s for s,v in section_analysis.items() if v['accuracy'] > 70]}, "
            f"Weak areas: {list(weak_topics.keys())}."
        )
    }

    return report

# -----------------------------
# Enhanced Student Report
# -----------------------------
@app.get("/students/{student_id}/report")
def get_student_report(student_id: str, pass_mark: float = Query(0.5)):
    if student_id not in candidates:
        raise HTTPException(status_code=404, detail="Student not found")

    student_responses = [r for r in responses if r.candidate_id == student_id]
    if not student_responses:
        raise HTTPException(status_code=404, detail="No responses found for student")

    section_scores = {}
    for sec in set(r.section for r in student_responses):
        sec_responses = [r for r in student_responses if r.section == sec]
        section_scores[sec] = sum(1 for r in sec_responses if r.correct) / len(sec_responses) * 100

    topic_scores = {}
    for topic in set(r.topic for r in student_responses):
        topic_responses = [r for r in student_responses if r.topic == topic]
        topic_scores[topic] = sum(1 for r in topic_responses if r.correct) / len(topic_responses) * 100

    assessment_performance = {}
    for aid in set(r.assessment_id for r in student_responses):
        assessment_responses = [r for r in student_responses if r.assessment_id == aid]
        total_questions = len(assessment_responses)
        correct_answers = sum(1 for r in assessment_responses if r.correct)
        assessment_performance[aid] = {
            "assessment_title": assessments[aid].title,
            "score": correct_answers,
            "total_questions": total_questions,
            "percent_score": correct_answers / total_questions * 100,
            "passed": (correct_answers / total_questions) >= pass_mark
        }

    section_time = {
        sec: statistics.mean([r.time_spent for r in student_responses if r.section == sec])
        for sec in set(r.section for r in student_responses)
    }

    strengths = [s for s, sc in section_scores.items() if sc > 70]
    weaknesses = [s for s, sc in section_scores.items() if sc < 50]

    executive_summary = (
        f"{candidates[student_id].name} from {candidates[student_id].college} "
        f"performed across {len(assessment_performance)} assessments. "
        f"Strengths: {strengths}, Weaknesses: {weaknesses}. "
        f"Top weak topics: {[t for t, sc in topic_scores.items() if sc < 50]}. "
        f"Recommended: Focus on weak sections and topics, practice mock tests, "
        f"and track progress in upcoming assessments."
    )

    return {
        "student": candidates[student_id].name,
        "college": candidates[student_id].college,
        "section_scores": section_scores,
        "topic_scores": topic_scores,
        "section_time_spent_avg": section_time,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "assessments": assessment_performance,
        "executive_summary": executive_summary
    }

# -----------------------------
# Single College Report
# -----------------------------
@app.get("/colleges/{college_name}/report")
def get_college_report(college_name: str):
    college_students = [cid for cid, c in candidates.items() if c.college.lower() == college_name.lower()]
    if not college_students:
        raise HTTPException(status_code=404, detail="College not found")

    student_scores = []
    for cid in college_students:
        student_responses = [r for r in responses if r.candidate_id == cid]
        if not student_responses:
            continue
        score = sum(1 for r in student_responses if r.correct)
        student_scores.append(score)

    if not student_scores:
        raise HTTPException(status_code=404, detail="No data for this college")

    return {
        "college": college_name,
        "num_students": len(college_students),
        "avg_score": statistics.mean(student_scores),
        "max_score": max(student_scores),
        "min_score": min(student_scores)
    }

# -----------------------------
# College Comparison Report
# -----------------------------
@app.get("/colleges/report")
def get_college_comparison():
    college_stats = {}
    for cid, student in candidates.items():
        student_responses = [r for r in responses if r.candidate_id == cid]
        if not student_responses:
            continue
        score = sum(1 for r in student_responses if r.correct)
        if student.college not in college_stats:
            college_stats[student.college] = []
        college_stats[student.college].append(score)

    return {
        college: {
            "avg_score": statistics.mean(scores),
            "max_score": max(scores),
            "min_score": min(scores)
        }
        for college, scores in college_stats.items()
    }

# -----------------------------
# Health Check
# -----------------------------
@app.get("/health")
def health_check():
    return {"status": "ok"}
