import React from 'react';
import { ThemeProvider as MuiThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import adminTheme from '../themes/adminTheme';

const AdminThemeProvider = ({ children }) => {
  // You can add theme overrides or modifications here if needed
  const theme = createTheme(adminTheme);

  return (
    <MuiThemeProvider theme={theme}>
      <CssBaseline />
      {children}
    </MuiThemeProvider>
  );
};

export default AdminThemeProvider;
