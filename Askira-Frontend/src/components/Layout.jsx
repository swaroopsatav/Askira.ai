// src/components/Layout.jsx
import React from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import { Box, AppBar, Toolbar, Button, Typography, Container } from '@mui/material';
import SmartToyIcon from '@mui/icons-material/SmartToy';

const Layout = () => {
  const location = useLocation();
  const isActive = (path) => location.pathname === path;

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <AppBar position="static" color="default" elevation={1}>
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Typography
                variant="h6"
                noWrap
                component={Link}
                to="/"
                sx={{
                  mr: 2,
                  fontWeight: 700,
                  color: 'primary.main',
                  textDecoration: 'none',
                  display: 'flex',
                  alignItems: 'center',
                }}
              >
                <SmartToyIcon sx={{ mr: 1 }} />
                Askira AI
              </Typography>
            </Box>
            
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Button
                component={Link}
                to="/"
                color="inherit"
                sx={{
                  color: isActive('/') ? 'primary.main' : 'text.primary',
                  fontWeight: isActive('/') ? 600 : 400,
                  '&:hover': {
                    backgroundColor: 'rgba(0, 0, 0, 0.04)',
                  },
                }}
              >
                Dashboard
              </Button>
              <Button
                component={Link}
                to="/challenges"
                color="inherit"
                sx={{
                  color: isActive('/challenges') ? 'primary.main' : 'text.primary',
                  fontWeight: isActive('/challenges') ? 600 : 400,
                  '&:hover': {
                    backgroundColor: 'rgba(0, 0, 0, 0.04)',
                  },
                }}
              >
                Challenges
              </Button>
              <Button
                component={Link}
                to="/report"
                color="inherit"
                sx={{
                  color: isActive('/report') ? 'primary.main' : 'text.primary',
                  fontWeight: isActive('/report') ? 600 : 400,
                  '&:hover': {
                    backgroundColor: 'rgba(0, 0, 0, 0.04)',
                  },
                }}
              >
                Study Report
              </Button>
              <Button
                component={Link}
                to="/ai-chat"
                variant="contained"
                color="primary"
                startIcon={<SmartToyIcon />}
                sx={{
                  ml: 1,
                  textTransform: 'none',
                  borderRadius: 2,
                  boxShadow: 'none',
                  '&:hover': {
                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)',
                  },
                }}
              >
                AI Chat
              </Button>
            </Box>
          </Toolbar>
        </Container>
      </AppBar>
      
      <Box component="main" sx={{ flex: 1, py: 4 }}>
        <Container maxWidth="xl">
          <Outlet />
        </Container>
      </Box>
      
      <Box component="footer" sx={{ py: 3, borderTop: '1px solid', borderColor: 'divider', mt: 'auto' }}>
        <Container maxWidth="xl">
          <Typography variant="body2" color="text.secondary" align="center">
            © {new Date().getFullYear()} Askira AI. All rights reserved.
          </Typography>
        </Container>
      </Box>
    </Box>
  );
};

export default Layout;
