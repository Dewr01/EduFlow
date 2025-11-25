import React, { useEffect, useState } from 'react';
import { Container, Typography, Grid, Card, CardContent, Button, Box } from '@mui/material';
import { Link } from 'react-router-dom';
import axios from 'axios';

const Dashboard = () => {
  const [user, setUser] = useState(null);
  const [courses, setCourses] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        const config = { headers: { Authorization: `Bearer ${token}` } };

        const userResponse = await axios.get('http://localhost:8000/auth/me', config);
        setUser(userResponse.data);

        const coursesResponse = await axios.get('http://localhost:8000/courses', config);
        setCourses(coursesResponse.data);
      } catch (err) {
        console.error(err);
      }
    };

    fetchData();
  }, []);

  if (!user) return <Typography>Loading...</Typography>;

  return (
    <Container maxWidth="lg" sx={{ mt: 4 }}>
      <Typography variant="h4" gutterBottom>
        Welcome, {user.name}!
      </Typography>
      <Typography variant="h6" gutterBottom>
        Your Role: {user.role}
      </Typography>

      <Box sx={{ mb: 4 }}>
        <Button variant="contained" component={Link} to="/courses" sx={{ mr: 2 }}>
          View All Courses
        </Button>
        {user.role === 'teacher' && (
          <Button variant="outlined" component={Link} to="/courses/new">
            Create Course
          </Button>
        )}
      </Box>

      <Typography variant="h5" gutterBottom>
        {user.role === 'teacher' ? 'Your Courses' : 'Available Courses'}
      </Typography>
      <Grid container spacing={3}>
        {courses.map((course) => (
          <Grid item xs={12} sm={6} md={4} key={course.id}>
            <Card>
              <CardContent>
                <Typography variant="h6">{course.title}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {course.description}
                </Typography>
                <Button component={Link} to={`/courses/${course.id}`} size="small">
                  View Details
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Container>
  );
};

export default Dashboard;