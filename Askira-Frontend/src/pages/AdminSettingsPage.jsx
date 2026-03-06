import React from 'react';
import { Container, Typography, Paper, Box } from '@mui/material';

const AdminSettingsPage = () => {
  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3, display: 'flex', flexDirection: 'column' }}>
        <Box mb={4}>
          <Typography variant="h4" component="h1" gutterBottom>
            Admin Settings
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Configure system settings and preferences
          </Typography>
        </Box>
        
        <Box>
          <Typography variant="h6" gutterBottom>
            Application Settings
          </Typography>
          <Typography variant="body1" color="text.secondary" paragraph>
            Configuration options will be available here.
          </Typography>
        </Box>
      </Paper>
    </Container>
  );
};

export default AdminSettingsPage;
