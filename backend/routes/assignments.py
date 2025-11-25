from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Assignment as AssignmentModel, Course as CourseModel, Submission as SubmissionModel, User
from schemas import AssignmentCreate, Assignment, SubmissionCreate, Submission
from auth import get_current_active_user
import os
import shutil

router = APIRouter(prefix="/assignments", tags=["assignments"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=Assignment)
async def create_assignment(
    assignment: AssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers and admins can create assignments")

    # Check if course exists and belongs to teacher (or admin can create for any)
    if current_user.role == "teacher":
        course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id, CourseModel.teacher_id == current_user.id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found or not owned by teacher")
    else:
        # Admin can create for any course
        course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

    db_assignment = AssignmentModel(**assignment.dict())
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment

@router.get("/", response_model=List[Assignment])
async def read_assignments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role == "teacher":
        # Teachers see assignments from their courses
        course_ids = db.query(CourseModel.id).filter(CourseModel.teacher_id == current_user.id).subquery()
        assignments = db.query(AssignmentModel).filter(AssignmentModel.course_id.in_(course_ids)).all()
    elif current_user.role == "admin":
        # Admins see all assignments
        assignments = db.query(AssignmentModel).all()
    else:
        # Students see all assignments (since no enrollment system)
        assignments = db.query(AssignmentModel).all()
    return assignments

@router.get("/course/{course_id}", response_model=List[Assignment])
async def read_assignments_by_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if user has access to the course
    course = db.query(CourseModel).filter(CourseModel.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view assignments for this course")

    assignments = db.query(AssignmentModel).filter(AssignmentModel.course_id == course_id).all()
    return assignments

@router.get("/{assignment_id}", response_model=Assignment)
async def read_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this assignment")

    return assignment

@router.post("/{assignment_id}/submit", response_model=Submission)
async def submit_assignment(
    assignment_id: int,
    content: str = None,
    file: UploadFile = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="Only students can submit assignments")
    
    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check if already submitted
    existing_submission = db.query(SubmissionModel).filter(
        SubmissionModel.assignment_id == assignment_id,
        SubmissionModel.student_id == current_user.id
    ).first()
    if existing_submission:
        raise HTTPException(status_code=400, detail="Assignment already submitted")
    
    file_path = None
    if file:
        file_path = f"{UPLOAD_DIR}/{current_user.id}_{assignment_id}_{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    
    db_submission = SubmissionModel(
        assignment_id=assignment_id,
        student_id=current_user.id,
        content=content,
        file_path=file_path
    )
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    return db_submission

@router.get("/{assignment_id}/submissions", response_model=List[Submission])
async def read_submissions(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    assignment = db.query(AssignmentModel).filter(AssignmentModel.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    course = db.query(CourseModel).filter(CourseModel.id == assignment.course_id).first()
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view submissions")

    submissions = db.query(SubmissionModel).filter(SubmissionModel.assignment_id == assignment_id).all()
    return submissions