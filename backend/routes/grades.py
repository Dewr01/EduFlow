from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Grade as GradeModel, Submission as SubmissionModel, Assignment as AssignmentModel, Course as CourseModel, User
from schemas import GradeCreate, Grade
from auth import get_current_active_user

router = APIRouter(prefix="/grades", tags=["grades"])

@router.post("/submission/{submission_id}", response_model=Grade)
async def create_or_update_grade(
    submission_id: int,
    grade: GradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers and admins can grade submissions")

    submission = db.query(SubmissionModel).filter(SubmissionModel.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == submission.assignment_id).first()
    course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()

    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to grade this submission")

    # Check if grade already exists
    existing_grade = db.query(GradeModel).filter(GradeModel.submission_id == submission_id).first()
    if existing_grade:
        # Update existing grade
        for key, value in grade.dict().items():
            setattr(existing_grade, key, value)
        db.commit()
        db.refresh(existing_grade)
        return existing_grade
    else:
        # Create new grade
        db_grade = GradeModel(**grade.dict(), submission_id=submission_id, graded_by=current_user.id)
        db.add(db_grade)
        db.commit()
        db.refresh(db_grade)
        return db_grade

@router.get("/submission/{submission_id}", response_model=Grade)
async def read_grade(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade = db.query(GradeModel).filter(GradeModel.submission_id == submission_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")

    submission = db.query(SubmissionModel).filter(SubmissionModel.id == submission_id).first()
    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == submission.assignment_id).first()
    course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()

    # Allow access if teacher owns the course, admin, or student owns the submission
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this grade")
    if current_user.role == "student" and submission.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this grade")

    return grade

@router.get("/assignment/{assignment_id}")
async def read_grades_by_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view grades for this assignment")

    grades = db.query(GradeModel).join(SubmissionModel).filter(SubmissionModel.assignment_id == assignment_id).all()
    return grades