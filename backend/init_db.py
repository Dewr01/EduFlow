from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, User, Course, Assignment
from auth import get_password_hash

def init_db():
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if admin user exists
        admin = db.query(User).filter(User.email == "admin@example.com").first()
        if not admin:
            # Create admin user
            admin = User(
                name="Admin User",
                email="admin@example.com",
                password_hash=get_password_hash("admin123"),
                role="admin"
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)

            # Create sample course
            course = Course(
                title="Introduction to Programming",
                description="Learn the basics of programming with Python",
                teacher_id=admin.id
            )
            db.add(course)
            db.commit()
            db.refresh(course)

            # Create sample assignment
            assignment = Assignment(
                course_id=course.id,
                title="Hello World Program",
                description="Write a simple Python program that prints 'Hello, World!'",
                deadline=None,
                submission_type="text"
            )
            db.add(assignment)
            db.commit()

            print("Database initialized with sample data")
        else:
            print("Admin user already exists")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()