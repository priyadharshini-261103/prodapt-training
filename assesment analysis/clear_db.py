from app.database import SessionLocal, CandidateORM, AssessmentORM, ResponseORM

def clear_database():
    db = SessionLocal()
    try:
        print("Clearing all data...")
        db.query(ResponseORM).delete()
        db.query(AssessmentORM).delete()
        db.query(CandidateORM).delete()
        db.commit()
        print("Database cleared successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    clear_database()
