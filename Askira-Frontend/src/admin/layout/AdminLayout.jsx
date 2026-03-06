import React from 'react';
import { Box, CssBaseline, useTheme } from '@mui/material';
import { Outlet } from 'react-router-dom';
import AdminSidebar from './AdminSidebar';
import AdminHeader from './AdminHeader';
import Notifications from '../../components/Notifications';

const AdminLayout = () => {
  const theme = useTheme();
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <CssBaseline />
      <AdminHeader onDrawerToggle={handleDrawerToggle} />
      <AdminSidebar
        mobileOpen={mobileOpen}
        onDrawerToggle={handleDrawerToggle}
      />
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          width: { sm: `calc(100% - ${theme.drawerWidth}px)` },
          ml: { sm: `${theme.drawerWidth}px` },
        }}
      >
        <Notifications />
        <Outlet />
      </Box>
    </Box>
  );
};

export default AdminLayout;
