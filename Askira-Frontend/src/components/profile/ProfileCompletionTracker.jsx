import React from 'react';
import { Box, Typography, LinearProgress, Paper, List, ListItem, ListItemIcon, ListItemText, Button } from '@mui/material';
import { CheckCircle, Cancel, ArrowForward } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const ProfileCompletionTracker = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  // If user data is not available or doesn't include completion data
  if (!user || typeof user.profile_completion_percentage === 'undefined') {
    return null;
  }

  const completionPercentage = user.profile_completion_percentage;
  const incompleteFields = user.profile_incomplete_fields || [];
  
  // Map field names to more user-friendly display names
  const fieldDisplayNames = {
    'email': 'Email Address',
    'username': 'Username',
    'firstname': 'First Name',
    'lastname': 'Last Name',
    'nickname': 'Nickname',
    'bio': 'Biography',
    'profile_picture': 'Profile Picture'
  };

  // Determine color based on completion percentage
  const getColorForPercentage = (percentage) => {
    if (percentage < 30) return 'error';
    if (percentage < 70) return 'warning';
    return 'success';
  };

  const handleEditProfile = () => {
    navigate('/profile/edit');
  };

  return (
    <Paper sx={{ p: 3, mb: 3 }}>
      <Box sx={{ mb: 2 }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
          <Typography variant="h6">Profile Completion</Typography>
          <Typography variant="h6" color={getColorForPercentage(completionPercentage)}>
            {Math.round(completionPercentage)}%
          </Typography>
        </Box>
        <LinearProgress 
          variant="determinate" 
          value={completionPercentage} 
          color={getColorForPercentage(completionPercentage)}
          sx={{ height: 10, borderRadius: 5 }}
        />
      </Box>

      {incompleteFields.length > 0 ? (
        <>
          <Typography variant="subtitle1" sx={{ mt: 2, mb: 1 }}>
            Complete your profile to get the most out of our platform:
          </Typography>
          <List dense>
            {incompleteFields.map((field) => (
              <ListItem key={field}>
                <ListItemIcon>
                  <Cancel color="error" fontSize="small" />
                </ListItemIcon>
                <ListItemText 
                  primary={fieldDisplayNames[field] || field} 
                  secondary="Missing information"
                />
              </ListItem>
            ))}
          </List>
          <Button 
            variant="contained" 
            color="primary" 
            endIcon={<ArrowForward />}
            onClick={handleEditProfile}
            sx={{ mt: 2 }}
          >
            Complete Your Profile
          </Button>
        </>
      ) : (
        <Box display="flex" alignItems="center" mt={2}>
          <CheckCircle color="success" sx={{ mr: 1 }} />
          <Typography>Your profile is complete! Thank you for providing all the information.</Typography>
        </Box>
      )}
    </Paper>
  );
};

export default ProfileCompletionTracker;