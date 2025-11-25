# Educational Platform

A comprehensive educational platform prototype built with FastAPI (backend) and React (frontend) that allows teachers to create courses and assignments, and students to submit work and receive grades.

## Features

### For Teachers
- Create and manage courses
- Add assignments with deadlines
- View student submissions
- Grade assignments and provide feedback
- Track course progress

### For Students
- Browse available courses
- View course materials and assignments
- Submit assignments (text or file)
- Track grades and feedback
- Monitor progress

## Tech Stack

- **Backend**: Python 3.12 + FastAPI
- **Frontend**: React + Material-UI
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT tokens
- **File Storage**: Local file system

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize the database with sample data:
   ```bash
   python init_db.py
   ```

4. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the React development server:
   ```bash
   npm start
   ```

The application will be available at `http://localhost:3000`

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Sample Users

The system comes with a pre-created admin user:

- **Email**: admin@example.com
- **Password**: admin123
- **Role**: Teacher

You can register additional users through the frontend.

## Project Structure

```
educational-platform/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # Authentication utilities
│   ├── routes/              # API route handlers
│   │   ├── auth.py
│   │   ├── courses.py
│   │   ├── assignments.py
│   │   └── grades.py
│   ├── requirements.txt
│   └── init_db.py          # Database initialization
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── database/
│   └── schema.sql          # Database schema
└── README.md
```

## Key API Endpoints

- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user info
- `GET /courses` - List courses
- `POST /courses` - Create course (teachers only)
- `GET /assignments/course/{course_id}` - Get assignments for a course
- `POST /assignments/{assignment_id}/submit` - Submit assignment
- `POST /grades/submission/{submission_id}` - Grade submission (teachers only)

## Development Notes

- The backend uses SQLite for development. For production, update `DATABASE_URL` in `database.py` to use PostgreSQL.
- File uploads are stored in the `backend/uploads/` directory.
- JWT tokens expire after 30 minutes.
- CORS is configured to allow requests from `http://localhost:3000`.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.