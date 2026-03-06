import React, { useState, useEffect } from 'react';
import { Card, CardContent, Typography, Grid, List, ListItem, ListItemText, CircularProgress, Divider, Box, Paper, Chip } from '@mui/material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { format } from 'date-fns';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';

const UserActivityDashboard = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [dashboardData, setDashboardData] = useState(null);
  const { token } = useAuth();

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        const response = await axios.get('/api/activity/dashboard/', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        setDashboardData(response.data.data);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
        setError('Failed to load dashboard data. Please try again later.');
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, [token]);

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="300px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="300px">
        <Typography color="error">{error}</Typography>
      </Box>
    );
  }

  if (!dashboardData) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="300px">
        <Typography>No activity data available.</Typography>
      </Box>
    );
  }

  const { recent_activities, activity_counts, activity_trends, total_activities, last_activity } = dashboardData;

  // Format activity type for display
  const formatActivityType = (type) => {
    return type
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  // Format date for display
  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return format(new Date(dateString), 'MMM dd, yyyy HH:mm');
  };

  // Format date for chart
  const formatChartDate = (dateString) => {
    return format(new Date(dateString), 'MMM dd');
  };

  // Prepare data for activity type chart
  const activityTypeData = activity_counts.map(item => ({
    name: formatActivityType(item.activity_type),
    count: item.count
  }));

  // Prepare data for activity trend chart
  const activityTrendData = activity_trends.map(item => ({
    name: formatChartDate(item.date),
    activities: item.count
  }));

  return (
    <Grid container spacing={3}>
      {/* Summary Cards */}
      <Grid item xs={12} md={6} lg={3}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>Total Activities</Typography>
            <Typography variant="h3">{total_activities}</Typography>
          </CardContent>
        </Card>
      </Grid>
      <Grid item xs={12} md={6} lg={3}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>Last Activity</Typography>
            <Typography variant="body1">{formatDate(last_activity)}</Typography>
          </CardContent>
        </Card>
      </Grid>
      <Grid item xs={12} md={6} lg={3}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>Most Common Activity</Typography>
            <Typography variant="body1">
              {activity_counts.length > 0 ? formatActivityType(activity_counts[0].activity_type) : 'N/A'}
            </Typography>
          </CardContent>
        </Card>
      </Grid>
      <Grid item xs={12} md={6} lg={3}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>Activity Types</Typography>
            <Typography variant="h3">{activity_counts.length}</Typography>
          </CardContent>
        </Card>
      </Grid>

      {/* Activity Trend Chart */}
      <Grid item xs={12} lg={8}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" gutterBottom>Activity Trend (Last 7 Days)</Typography>
          <Box height={300}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={activityTrendData}
                margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="activities" stroke="#8884d8" activeDot={{ r: 8 }} />
              </LineChart>
            </ResponsiveContainer>
          </Box>
        </Paper>
      </Grid>

      {/* Activity Types Chart */}
      <Grid item xs={12} lg={4}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" gutterBottom>Activity Types</Typography>
          <Box height={300}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={activityTypeData}
                layout="vertical"
                margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" />
                <YAxis dataKey="name" type="category" width={100} />
                <Tooltip />
                <Bar dataKey="count" fill="#8884d8" />
              </BarChart>
            </ResponsiveContainer>
          </Box>
        </Paper>
      </Grid>

      {/* Recent Activities */}
      <Grid item xs={12}>
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" gutterBottom>Recent Activities</Typography>
          <List>
            {recent_activities.map((activity, index) => (
              <React.Fragment key={activity.id}>
                <ListItem alignItems="flex-start">
                  <ListItemText
                    primary={
                      <Box display="flex" alignItems="center">
                        <Typography variant="subtitle1" component="span">
                          {formatActivityType(activity.activity_type)}
                        </Typography>
                        <Box ml={1}>
                          <Chip 
                            label={formatDate(activity.timestamp)} 
                            size="small" 
                            variant="outlined" 
                          />
                        </Box>
                      </Box>
                    }
                    secondary={
                      <Typography variant="body2" color="textSecondary">
                        {activity.description || 'No description available'}
                      </Typography>
                    }
                  />
                </ListItem>
                {index < recent_activities.length - 1 && <Divider />}
              </React.Fragment>
            ))}
            {recent_activities.length === 0 && (
              <ListItem>
                <ListItemText primary="No recent activities" />
              </ListItem>
            )}
          </List>
        </Paper>
      </Grid>
    </Grid>
  );
};

export default UserActivityDashboard;