# app/main.py
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import logging

from app.models import SeedConfig
from app.database import SessionLocal, init_db
from app.analytics import (
    generate_assessment_report,
    generate_student_report,
    generate_college_report,
)
from app.report_generator import ReportExporter
from app.seed import seed_data

# -----------------------------------------------------
# Configure Logging
# -----------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# -----------------------------------------------------
# App Initialization
# -----------------------------------------------------
app = FastAPI(
    title="Enterprise Assessment Analytics",
    version="2.3",
    description="API for managing assessments, analytics, and reporting across colleges and students."
)

# Initialize DB schema
init_db()


# -----------------------------------------------------
# Database Dependency
# -----------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------------------------------
# Health Check
# -----------------------------------------------------
@app.get("/", tags=["Health"])
def root():
    """Root health check endpoint."""
    return {"status": "ok", "message": "Assessment Analytics API is running"}


# -----------------------------------------------------
# Seed Demo Data
# -----------------------------------------------------
@app.post("/seed", tags=["Admin"])
def seed_endpoint(config: SeedConfig, db: Session = Depends(get_db)):
    """Seed the database with demo or custom config data."""
    try:
        result = seed_data(config, db)
        return {"message": "Seeding completed", "details": result}
    except Exception:
        logger.exception("Error while seeding data")
        raise HTTPException(status_code=500, detail="Failed to seed database")


# -----------------------------------------------------
# Assessment Report
# -----------------------------------------------------
@app.get("/assessments/{assessment_id}/report", tags=["Reports"])
def assessment_report(assessment_id: str, db: Session = Depends(get_db)):
    """Generate a detailed report for a given assessment."""
    try:
        return generate_assessment_report(db, assessment_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {assessment_id} not found"
        )


# -----------------------------------------------------
# Student Report
# -----------------------------------------------------
@app.get("/students/{student_id}/report", tags=["Reports"])
def student_report(student_id: str, db: Session = Depends(get_db)):
    """Generate a report for a given student."""
    try:
        return generate_student_report(db, student_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# -----------------------------------------------------
# College Report
# -----------------------------------------------------
@app.get("/colleges/{college_name}/report", tags=["Reports"])
def college_report(college_name: str, db: Session = Depends(get_db)):
    """Generate a report for all assessments in a college."""
    try:
        return generate_college_report(db, college_name)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# -----------------------------------------------------
# Export: Assessments
# -----------------------------------------------------
from fastapi.responses import StreamingResponse

# ----------------------------
# Assessment Excel Export
# ----------------------------
@app.get("/assessments/{assessment_id}/export/excel", tags=["Export"])
def export_assessment_excel(assessment_id: str, db: Session = Depends(get_db)):
    try:
        report = generate_assessment_report(db, assessment_id)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_excel()
    except ValueError:
        raise HTTPException(status_code=404, detail="Assessment not found")
    except Exception:
        logger.exception("Error exporting Excel")
        raise HTTPException(status_code=500, detail="Failed to export Excel")

    return StreamingResponse(
        bio,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=assessment_{assessment_id}.xlsx"}
    )

# ----------------------------
# Assessment PDF Export
# ----------------------------
@app.get("/assessments/{assessment_id}/export/pdf", tags=["Export"])
def export_assessment_pdf(assessment_id: str, db: Session = Depends(get_db)):
    try:
        report = generate_assessment_report(db, assessment_id)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_pdf()
    except ValueError:
        raise HTTPException(status_code=404, detail="Assessment not found")
    except Exception:
        logger.exception("Error exporting PDF")
        raise HTTPException(status_code=500, detail="Failed to export PDF")

    return StreamingResponse(
        bio,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=assessment_{assessment_id}.pdf"}
    )

# ----------------------------
# Student Excel Export
# ----------------------------
@app.get("/students/{student_id}/export/excel", tags=["Export"])
def export_student_excel(student_id: str, db: Session = Depends(get_db)):
    try:
        report = generate_student_report(db, student_id)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_excel()
    except ValueError:
        raise HTTPException(status_code=404, detail="Student not found")
    except Exception:
        logger.exception("Error exporting Excel")
        raise HTTPException(status_code=500, detail="Failed to export Excel")

    return StreamingResponse(
        bio,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=student_{student_id}.xlsx"}
    )

# ----------------------------
# Student PDF Export
# ----------------------------
@app.get("/students/{student_id}/export/pdf", tags=["Export"])
def export_student_pdf(student_id: str, db: Session = Depends(get_db)):
    try:
        report = generate_student_report(db, student_id)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_pdf()
    except ValueError:
        raise HTTPException(status_code=404, detail="Student not found")
    except Exception:
        logger.exception("Error exporting PDF")
        raise HTTPException(status_code=500, detail="Failed to export PDF")

    return StreamingResponse(
        bio,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=student_{student_id}.pdf"}
    )

# ----------------------------
# College Excel Export
# ----------------------------
@app.get("/colleges/{college_name}/export/excel", tags=["Export"])
def export_college_excel(college_name: str, db: Session = Depends(get_db)):
    try:
        report = generate_college_report(db, college_name)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_excel()
    except ValueError:
        raise HTTPException(status_code=404, detail="College not found")
    except Exception:
        logger.exception("Error exporting Excel")
        raise HTTPException(status_code=500, detail="Failed to export Excel")

    return StreamingResponse(
        bio,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=college_{college_name}.xlsx"}
    )

# ----------------------------
# College PDF Export
# ----------------------------
@app.get("/colleges/{college_name}/export/pdf", tags=["Export"])
def export_college_pdf(college_name: str, db: Session = Depends(get_db)):
    try:
        report = generate_college_report(db, college_name)
        exporter = ReportExporter(report.dict())
        bio = exporter.to_pdf()
    except ValueError:
        raise HTTPException(status_code=404, detail="College not found")
    except Exception:
        logger.exception("Error exporting PDF")
        raise HTTPException(status_code=500, detail="Failed to export PDF")

    return StreamingResponse(
        bio,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=college_{college_name}.pdf"}
    )
