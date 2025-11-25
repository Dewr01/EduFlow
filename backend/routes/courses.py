from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Course as CourseModel, User
from schemas import CourseCreate, Course as CourseSchema
from auth import get_current_active_user

router = APIRouter(prefix="/courses", tags=["courses"])

@router.post("/", response_model=CourseSchema)
async def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ("teacher", "admin"):
        raise HTTPException(status_code=403, detail="Only teachers and admins can create courses")

    db_course = CourseModel(**course.dict(), teacher_id=current_user.id)
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

@router.get("/", response_model=List[CourseSchema])
async def read_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role == "teacher":
        courses = db.query(CourseModel).filter(CourseModel.teacher_id == current_user.id).offset(skip).limit(limit).all()
    elif current_user.role == "admin":
        # Admin can see all courses
        courses = db.query(CourseModel).offset(skip).limit(limit).all()
    else:
        # For students, return all courses (in a real app, might need enrollment logic)
        courses = db.query(CourseModel).offset(skip).limit(limit).all()
    return courses

@router.get("/{course_id}", response_model=CourseSchema)
async def read_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    course = db.query(CourseModel).filter(CourseModel.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    # Check if user has access (teacher owns it, admin can view all, student can view)
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this course")

    return course

@router.put("/{course_id}", response_model=CourseSchema)
async def update_course(
    course_id: int,
    course_update: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    course = db.query(CourseModel).filter(CourseModel.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    if not (
        (current_user.role == "teacher" and course.teacher_id == current_user.id)
        or current_user.role == "admin"
    ):
        raise HTTPException(status_code=403, detail="Not authorized to update this course")

    for key, value in course_update.dict().items():
        setattr(course, key, value)

    db.commit()
    db.refresh(course)
    return course

@router.delete("/{course_id}")
async def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    course = db.query(CourseModel).filter(CourseModel.id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    if not (
        (current_user.role == "teacher" and course.teacher_id == current_user.id)
        or current_user.role == "admin"
    ):
        raise HTTPException(status_code=403, detail="Not authorized to delete this course")

    db.delete(course)
    db.commit()
    return {"message": "Course deleted successfully"}