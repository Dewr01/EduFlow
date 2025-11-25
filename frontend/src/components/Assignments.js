import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Button,
  Box,
  Chip,
  Card,
  CardContent
} from '@mui/material';
import axios from 'axios';

const Assignments = () => {
  const [assignments, setAssignments] = useState([]);
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchAssignments();
    fetchCourses();
  }, []);

  const fetchAssignments = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get('http://localhost:8000/assignments', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAssignments(response.data);
    } catch (err) {
      setError('Failed to load assignments');
      console.error(err);
    }
  };

  const fetchCourses = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get('http://localhost:8000/courses', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCourses(response.data);
      setLoading(false);
    } catch (err) {
      setError('Failed to load courses');
      console.error(err);
      setLoading(false);
    }
  };

  const getCourseTitle = (courseId) => {
    const course = courses.find(c => c.id === courseId);
    return course ? course.title : 'Unknown Course';
  };

  if (loading) return <Typography>Loading...</Typography>;
  if (error) return <Typography color="error">{error}</Typography>;

  return (
    <Container>
      <Typography variant="h4" gutterBottom>Assignments</Typography>

      {assignments.length === 0 ? (
        <Typography>No assignments available.</Typography>
      ) : (
        <Box>
          {assignments.map((assignment) => (
            <Card key={assignment.id} sx={{ mb: 2 }}>
              <CardContent>
                <Typography variant="h6">{assignment.title}</Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                  Course: {getCourseTitle(assignment.course_id)}
                </Typography>
                <Typography variant="body1" sx={{ mb: 1 }}>
                  {assignment.description}
                </Typography>
                <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
                  <Chip
                    label={`Type: ${assignment.submission_type}`}
                    size="small"
                  />
                  {assignment.deadline && (
                    <Chip
                      label={`Deadline: ${new Date(assignment.deadline).toLocaleDateString()}`}
                      size="small"
                      color="warning"
                    />
                  )}
                </Box>
                <Button
                  variant="outlined"
                  size="small"
                  onClick={() => window.location.href = `/assignments/${assignment.id}`}
                >
                  View Details
                </Button>
              </CardContent>
            </Card>
          ))}
        </Box>
      )}
    </Container>
  );
};

export default Assignments;