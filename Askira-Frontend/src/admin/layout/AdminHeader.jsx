import React from 'react';
import { AppBar, IconButton, Toolbar, Typography, useTheme } from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import { useAuth } from '../../contexts/AuthContext';

const AdminHeader = ({ onDrawerToggle }) => {
  const theme = useTheme();
  const { currentUser } = useAuth();

  return (
    <AppBar
      position="fixed"
      sx={{
        width: { sm: `calc(100% - ${theme.drawerWidth}px)` },
        ml: { sm: `${theme.drawerWidth}px` },
      }}
    >
      <Toolbar>
        <IconButton
          color="inherit"
          aria-label="open drawer"
          edge="start"
          onClick={onDrawerToggle}
          sx={{ mr: 2, display: { sm: 'none' } }}
        >
          <MenuIcon />
        </IconButton>
        <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
          Admin Dashboard
        </Typography>
        {currentUser && (
          <Typography variant="subtitle1">
            {currentUser.email || 'Admin User'}
          </Typography>
        )}
      </Toolbar>
    </AppBar>
  );
};

export default AdminHeader;
