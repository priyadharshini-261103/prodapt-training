# analytics.py
import statistics
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import matplotlib.pyplot as plt
import io, base64, logging

from .models import AssessmentReport, StudentReport, CollegeReport
from .database import CandidateORM, AssessmentORM, ResponseORM
from .ai_summary import generate_ai_summary

# ----------------------------------------------------------
# Logging
# ----------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ----------------------------------------------------------
# Utility functions
# ----------------------------------------------------------
def safe_mean(values: List[float], default: float = 0.0) -> float:
    return statistics.mean(values) if values else default

def calc_accuracy(responses: List[ResponseORM]) -> float:
    return (sum(1 for r in responses if r.correct) / len(responses) * 100) if responses else 0.0

def calc_avg_time(responses: List[ResponseORM]) -> float:
    return safe_mean([r.time_spent for r in responses])

def plot_bar_chart(data: Dict[str, float], title: str, xlabel: str, ylabel: str) -> str:
    """Return base64 string of bar chart (for embedding in HTML/PDF)."""
    if not data:
        return ""
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(data.keys(), data.values(), color="skyblue", edgecolor="black")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=30, ha="right")
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("utf-8")

# ----------------------------------------------------------
# Shared Analysis Helpers
# ----------------------------------------------------------
def analyze_sections(responses: List[ResponseORM]) -> Dict[str, Dict[str, float]]:
    return {
        sec: {
            "accuracy": calc_accuracy([r for r in responses if r.section == sec]),
            "avg_time_spent": calc_avg_time([r for r in responses if r.section == sec]),
        }
        for sec in set(r.section for r in responses)
    }

def analyze_topics(responses: List[ResponseORM]) -> Dict[str, float]:
    return {
        topic: calc_accuracy([r for r in responses if r.topic == topic])
        for topic in set(r.topic for r in responses)
    }

def summarize_trends(db: Session, past_n: int = 3):
    """Return last N assessment average scores (trend)."""
    past_assessments = db.query(AssessmentORM).order_by(AssessmentORM.date.desc()).limit(past_n).all()
    trends = []
    for a in past_assessments:
        past_responses = db.query(ResponseORM).filter(ResponseORM.assessment_id == a.id).all()
        if not past_responses:
            continue
        scores = {
            cid: sum(1 for r in past_responses if r.candidate_id == cid and r.correct)
            for cid in set(r.candidate_id for r in past_responses)
        }
        trends.append({"assessment": a.title, "avg_score": safe_mean(list(scores.values()))})
    return trends

# ----------------------------------------------------------
# Assessment Report
# ----------------------------------------------------------
def generate_assessment_report(
    db: Session,
    assessment_id: str,
    pass_mark: float = 0.5,
    past_n: int = 3,
    strong_threshold: float = 70,
    weak_threshold: float = 50
) -> AssessmentReport:
    assessment = db.query(AssessmentORM).filter_by(id=assessment_id).first()
    if not assessment:
        raise ValueError("Assessment not found")

    responses = db.query(ResponseORM).filter(ResponseORM.assessment_id == assessment_id).all()
    if not responses:
        raise ValueError("No responses found")

    candidate_ids = set(r.candidate_id for r in responses)
    total_questions = len(responses) / len(candidate_ids) if candidate_ids else 0

    # Scores
    scores = {cid: sum(1 for r in responses if r.candidate_id == cid and r.correct) for cid in candidate_ids}
    avg_score = safe_mean(list(scores.values()))
    pass_count = sum(1 for s in scores.values() if s >= total_questions * pass_mark)
    pass_rate = (pass_count / len(candidate_ids) * 100) if candidate_ids else 0

    # Analyses
    section_analysis = analyze_sections(responses)
    topic_analysis = analyze_topics(responses)
    skill_gaps = {t: acc for t, acc in topic_analysis.items() if acc < weak_threshold}
    trend_analysis = summarize_trends(db, past_n)

    # Executive summary
    strong_sections = [s for s, d in section_analysis.items() if d["accuracy"] >= strong_threshold]
    trend_text = ", ".join([f"{t['assessment']} ({t['avg_score']:.1f})" for t in trend_analysis]) if trend_analysis else "No data"

    executive_summary = (
        f"Assessment '{assessment.title}' had {len(candidate_ids)} students. "
        f"Average score: {avg_score:.2f}, Pass rate: {pass_rate:.1f}%. "
        f"Strong sections: {', '.join(strong_sections) if strong_sections else 'None'}. "
        f"Weak areas: {', '.join(skill_gaps.keys()) if skill_gaps else 'None'}. "
        f"Recent trends: {trend_text}."
    )

    return AssessmentReport(
        assessment_id=assessment.id,
        assessment=assessment.title,
        date=str(assessment.date.date()),
        overall_metrics={
            "num_candidates": len(candidate_ids),
            "average_score": avg_score,
            "highest_score": max(scores.values()) if scores else 0,
            "lowest_score": min(scores.values()) if scores else 0,
            "pass_rate": pass_rate,
        },
        question_analysis={},  # optional expansion
        section_analysis=section_analysis,
        skill_gaps=skill_gaps,
        trend_analysis=trend_analysis,
        executive_summary=executive_summary,
        charts={
            "section_accuracy": plot_bar_chart({s: d["accuracy"] for s, d in section_analysis.items()},
                                               "Section Accuracy", "Section", "Accuracy (%)"),
            "topic_accuracy": plot_bar_chart(topic_analysis, "Topic Accuracy", "Topic", "Accuracy (%)")
        },
        ai_summary=generate_ai_summary({
            "title": assessment.title,
            "avg_score": avg_score,
            "pass_rate": pass_rate,
            "strengths": strong_sections,
            "weaknesses": list(skill_gaps.keys())
        })
    )

# ----------------------------------------------------------
# Student Report
# ----------------------------------------------------------
def generate_student_report(
    db: Session,
    student_id: str,
    pass_mark: float = 0.5,
    strong_threshold: float = 70,
    weak_threshold: float = 50
) -> StudentReport:
    student = db.query(CandidateORM).filter_by(id=student_id).first()
    if not student:
        raise ValueError("Student not found")

    responses = db.query(ResponseORM).filter(ResponseORM.candidate_id == student_id).all()
    if not responses:
        raise ValueError("No responses found for student")

    section_scores = {sec: calc_accuracy([r for r in responses if r.section == sec]) for sec in set(r.section for r in responses)}
    topic_scores = {topic: calc_accuracy([r for r in responses if r.topic == topic]) for topic in set(r.topic for r in responses)}
    section_time_avg = {sec: calc_avg_time([r for r in responses if r.section == sec]) for sec in set(r.section for r in responses)}

    # Assessment-wise
    assessments = {a.id: a.title for a in db.query(AssessmentORM).all()}
    assessment_performance = {}
    for aid in set(r.assessment_id for r in responses):
        aid_res = [r for r in responses if r.assessment_id == aid]
        correct = sum(1 for r in aid_res if r.correct)
        total = len(aid_res)
        percent = (correct / total * 100) if total else 0
        assessment_performance[aid] = {
            "assessment_title": assessments.get(aid, "Unknown"),
            "score": correct,
            "total_questions": total,
            "percent_score": percent,
            "passed": percent >= (pass_mark * 100),
        }

    strengths = [s for s, sc in section_scores.items() if sc >= strong_threshold]
    weaknesses = [s for s, sc in section_scores.items() if sc < weak_threshold]

    trend_text = ", ".join([f"{p['assessment_title']} ({p['percent_score']:.1f}%)" for p in assessment_performance.values()])

    executive_summary = (
        f"{student.name} from {student.college} showed strengths in {', '.join(strengths) if strengths else 'None'}. "
        f"Weaknesses: {', '.join(weaknesses) if weaknesses else 'None'}. "
        f"Assessment trend: {trend_text}."
    )

    return StudentReport(
        student_id=student.id,
        student=student.name,
        college=student.college,
        section_scores=section_scores,
        topic_scores=topic_scores,
        section_time_spent_avg=section_time_avg,
        strengths=strengths,
        weaknesses=weaknesses,
        assessments=assessment_performance,
        executive_summary=executive_summary,
        charts={
            "section_scores": plot_bar_chart(section_scores, "Section Scores", "Section", "Accuracy (%)"),
            "topic_scores": plot_bar_chart(topic_scores, "Topic Scores", "Topic", "Accuracy (%)")
        },
        ai_summary=generate_ai_summary({
            "student": student.name,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "trend": list(assessment_performance.values())
        })
    )

# ----------------------------------------------------------
# College Report
# ----------------------------------------------------------
def generate_college_report(
    db: Session,
    college_name: str,
    assessment_id: Optional[str] = None,
    strong_threshold: float = 70,
    weak_threshold: float = 50
) -> CollegeReport:
    students = db.query(CandidateORM).filter(func.lower(CandidateORM.college) == college_name.lower()).all()
    if not students:
        raise ValueError("College not found")

    student_ids = [s.id for s in students]
    query = db.query(ResponseORM).filter(ResponseORM.candidate_id.in_(student_ids))
    if assessment_id:
        query = query.filter(ResponseORM.assessment_id == assessment_id)
    responses = query.all()
    if not responses:
        raise ValueError("No responses found for college")

    scores = {cid: sum(1 for r in responses if r.candidate_id == cid and r.correct) for cid in student_ids}
    avg_score = safe_mean(list(scores.values()))

    section_analysis = analyze_sections(responses)
    topic_analysis = analyze_topics(responses)
    skill_gaps = {t: acc for t, acc in topic_analysis.items() if acc < weak_threshold}

    strong_sections = [s for s, d in section_analysis.items() if d["accuracy"] >= strong_threshold]
    executive_summary = (
        f"College '{college_name}' had {len(students)} students. "
        f"Avg score: {avg_score:.2f}. "
        f"Strong sections: {', '.join(strong_sections) if strong_sections else 'None'}. "
        f"Skill gaps: {', '.join(skill_gaps.keys()) if skill_gaps else 'None'}."
    )

    return CollegeReport(
        college=college_name,
        num_students=len(students),
        avg_score=avg_score,
        max_score=max(scores.values()) if scores else 0,
        min_score=min(scores.values()) if scores else 0,
        section_analysis=section_analysis,
        topic_analysis=topic_analysis,
        skill_gaps=skill_gaps,
        executive_summary=executive_summary,
        charts={
            "section_accuracy": plot_bar_chart({s: d["accuracy"] for s, d in section_analysis.items()},
                                               "Section Accuracy", "Section", "Accuracy (%)"),
            "topic_accuracy": plot_bar_chart(topic_analysis, "Topic Accuracy", "Topic", "Accuracy (%)")
        },
        ai_summary=generate_ai_summary({
            "college": college_name,
            "avg_score": avg_score,
            "strengths": strong_sections,
            "weaknesses": list(skill_gaps.keys())
        })
    )
