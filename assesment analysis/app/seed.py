# seed.py
import random
import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import init_db, CandidateORM, AssessmentORM, ResponseORM

SECTIONS = ["Math", "Science", "English", "Programming"]
TOPICS = {
    "Math": ["Algebra", "Geometry", "Data Interpretation"],
    "Science": ["Physics", "Biology", "Chemistry"],
    "English": ["Grammar", "Comprehension", "Vocabulary"],
    "Programming": ["Algorithms", "OOP", "Data Structures"]
}
DIFFICULTIES = ["Easy", "Medium", "Hard"]
PROGRAMMING_LANGUAGES = ["C", "C++", "Java", "Python"]


# -----------------------------
# Helper to create random response
# -----------------------------
def random_response(candidate_id, assessment_id, section, topic):
    return ResponseORM(
        id=str(uuid.uuid4()),
        candidate_id=candidate_id,
        assessment_id=assessment_id,
        section=section,
        topic=topic,
        question=f"{topic}_Q{random.randint(1,5)}",
        correct=random.choice([True, False]),
        time_spent=random.uniform(20, 180),
        difficulty=random.choice(DIFFICULTIES)
    )


# -----------------------------
# Seed Function
# -----------------------------
def seed_data(config, db: Session):
    """
    Seed the database using given config and db session.
    config: object with .colleges, .num_candidates, .num_assessments
    db: SQLAlchemy session
    """
    init_db()

    # Clear existing data
    db.query(ResponseORM).delete()
    db.query(AssessmentORM).delete()
    db.query(CandidateORM).delete()
    db.commit()

    # Add candidates
    candidate_objs = []
    for i in range(config.num_candidates):
        cid = str(uuid.uuid4())
        candidate_objs.append(
            CandidateORM(
                id=cid,
                name=f"Student_{i+1}",
                college=random.choice(config.colleges)
            )
        )
    db.bulk_save_objects(candidate_objs)
    db.commit()

    # Add assessments and responses
    for i in range(config.num_assessments):
        aid = str(uuid.uuid4())
        selected_candidates = random.sample(candidate_objs, k=min(30, len(candidate_objs)))
        assessment = AssessmentORM(
            id=aid,
            title=f"Assessment_{i+1}",
            date=datetime.now() - timedelta(days=random.randint(0, 30))
        )
        db.add(assessment)
        db.commit()

        responses_list = []
        for candidate in selected_candidates:
            for sec in SECTIONS:
                for topic in TOPICS[sec]:
                    for q in range(5):
                        resp = random_response(candidate.id, assessment.id, sec, topic)
                        if sec == "Programming":
                            resp.language = random.choice(PROGRAMMING_LANGUAGES)
                        responses_list.append(resp)
        db.bulk_save_objects(responses_list)
        db.commit()

    print(f"Seeded {config.num_candidates} candidates, {config.num_assessments} assessments, and responses successfully.")
