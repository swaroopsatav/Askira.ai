import React from 'react';
import { ThemeProvider, CssBaseline, StyledEngineProvider } from '@mui/material';
import { Routes, Route, Navigate } from 'react-router-dom';
import { SWRConfig } from 'swr';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { GoogleOAuthProvider } from '@react-oauth/google';

// Theme
import adminTheme from '../themes/adminTheme';

// Layout
import MainLayout from './layout/MainLayout';

// Pages
import Dashboard from '../pages/admin/Dashboard';

// Utils
import { fetcher } from './utils/request';

// Styles
import '../styles/global.scss';
import 'simplebar-react/dist/simplebar.min.css';

// Fonts
import '@fontsource/open-sans/300.css';
import '@fontsource/open-sans/400.css';
import '@fontsource/open-sans/500.css';
import '@fontsource/open-sans/600.css';

// Initialize Query Client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

const AdminDashboard = () => {
  return (
    <StyledEngineProvider injectFirst>
      <ThemeProvider theme={adminTheme}>
        <CssBaseline />
        <QueryClientProvider client={queryClient}>
          <SWRConfig
            value={{
              fetcher,
              revalidateOnFocus: false,
            }}
          >
            <GoogleOAuthProvider clientId={import.meta.env.VITE_GOOGLE_CLIENT_ID}>
              <MainLayout>
                <Routes>
                  <Route path="/" element={<Navigate to="dashboard" replace />} />
                  <Route path="dashboard" element={<Dashboard />} />
                  <Route path="*" element={<Navigate to="dashboard" replace />} />
                </Routes>
              </MainLayout>
              <ReactQueryDevtools initialIsOpen={false} position="bottom-right" />
            </GoogleOAuthProvider>
          </SWRConfig>
        </QueryClientProvider>
      </ThemeProvider>
    </StyledEngineProvider>
  );
};

export default AdminDashboard;
