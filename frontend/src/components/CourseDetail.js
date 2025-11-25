import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import {
  Container,
  Typography,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Button,
  Box,
  Chip
} from '@mui/material';
import axios from 'axios';

const CourseDetail = () => {
  const { id } = useParams();
  const [course, setCourse] = useState(null);
  const [assignments, setAssignments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCourse();
    fetchAssignments();
  }, [id]);

  const fetchCourse = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`http://localhost:8000/courses/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCourse(response.data);
    } catch (err) {
      setError('Failed to load course');
      console.error(err);
    }
  };

  const fetchAssignments = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`http://localhost:8000/assignments/course/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAssignments(response.data);
    } catch (err) {
      console.error('Failed to load assignments', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Typography>Loading...</Typography>;
  if (error) return <Typography color="error">{error}</Typography>;

  return (
    <Container>
      {course && (
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h4" gutterBottom>{course.title}</Typography>
            <Typography variant="body1" color="text.secondary">
              {course.description}
            </Typography>
            <Typography variant="body2" sx={{ mt: 1 }}>
              Created: {new Date(course.created_at).toLocaleDateString()}
            </Typography>
          </CardContent>
        </Card>
      )}

      <Typography variant="h5" gutterBottom sx={{ mt: 3 }}>
        Assignments
      </Typography>

      {assignments.length === 0 ? (
        <Typography>No assignments yet.</Typography>
      ) : (
        <List>
          {assignments.map((assignment) => (
            <ListItem key={assignment.id} divider>
              <ListItemText
                primary={assignment.title}
                secondary={
                  <Box>
                    <Typography variant="body2">{assignment.description}</Typography>
                    <Box sx={{ mt: 1 }}>
                      <Chip
                        label={`Type: ${assignment.submission_type}`}
                        size="small"
                        sx={{ mr: 1 }}
                      />
                      {assignment.deadline && (
                        <Chip
                          label={`Deadline: ${new Date(assignment.deadline).toLocaleDateString()}`}
                          size="small"
                          color="warning"
                        />
                      )}
                    </Box>
                  </Box>
                }
              />
              <Button
                variant="outlined"
                size="small"
                onClick={() => window.location.href = `/assignments/${assignment.id}`}
              >
                View Details
              </Button>
            </ListItem>
          ))}
        </List>
      )}
    </Container>
  );
};

export default CourseDetail;