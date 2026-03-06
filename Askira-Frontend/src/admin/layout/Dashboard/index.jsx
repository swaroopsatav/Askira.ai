import React from 'react';
import { Outlet } from 'react-router-dom';
import { Box } from '@mui/material';

// Components
import Header from '../Header';
import Footer from '../Footer';

const DashboardLayout = () => {
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Header />
      <Box 
        component="main" 
        sx={{ 
          flexGrow: 1, 
          pt: 8, // Account for the header height
          backgroundColor: 'background.default',
          minHeight: '100vh'
        }}
      >
        <Outlet />
      </Box>
      <Footer />
    </Box>
  );
};

export default DashboardLayout;
