// import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
// import { Box } from '@mui/material';
// import AdminDashboard from './admin/AdminDashboard';
// import './styles/global.scss'; // adjust the path if necessary
//
// // Main App Content
// const MainContent = () => (
//   <Box sx={{ p: 3 }}>
//     <h1>Welcome to Askira.ai</h1>
//     <p>This is the main application content.</p>
//   </Box>
// );
//
// function App() {
//   return (
//     <Router>
//       <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
//         <Routes>
//           <Route path="/" element={<MainContent />} />
//           <Route path="/admin/*" element={<AdminDashboard />} />
//           <Route path="*" element={<div>404 - Page Not Found</div>} />
//         </Routes>
//       </Box>
//     </Router>
//   );
// }
//export default App;

import { BrowserRouter as Router, Navigate, Route, Routes, Outlet } from 'react-router-dom';
import { Suspense, useEffect, lazy, useState } from 'react';
import { ThemeProvider, CssBaseline, Box, CircularProgress, Typography, createTheme } from '@mui/material';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { NotificationProvider, useNotification } from './contexts/NotificationContext';
import { ProgressProvider } from './contexts/ProgressContext';
import { GoogleOAuthProvider } from '@react-oauth/google';
import { HelmetProvider } from 'react-helmet-async';
import { ErrorBoundary } from 'react-error-boundary';

// Page components will be lazy loaded below

// Utils
import { initPerformanceMonitoring } from './utils/performanceMonitoring';
import { initFacebookSDK } from './utils/socialAuth';
import { ensureCSRFToken, getCSRFToken } from './utils/csrf';

// Theme
import theme from './theme';
import AdminThemeProvider from './admin/AdminThemeProvider';

// Styles
import './admin/assets/scss/style.scss';
import '@fontsource/inter/300.css';

// Fonts
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/700.css';

// Layouts
const MainLayout = lazy(() => import('./layouts/MainLayout'));

// Components
const Notifications = lazy(() => import('./components/Notifications'));
const Header = lazy(() => import('./components/Header'));
const ProtectedRoute = lazy(() => import('./components/ProtectedRoute'));
const AdminRoute = lazy(() => import('./components/AdminRoute'));

// Global styles
import './styles/global.scss';

// Import LoadingComponent
import LoadingComponent from './components/LoadingComponent';
import Unauthorized from './components/Unauthorized';

// Create loading components with different messages for better UX
const PageLoading = () => <LoadingComponent size="lg" message="Loading page..." fullScreen={false} />;
const AuthLoading = () => <LoadingComponent size="md" message="Preparing authentication..." fullScreen={false} />;
const AdminLoading = () => <LoadingComponent size="lg" message="Loading admin panel..." fullScreen={false} />;

// CSRF Initialization Component
const CSRFInitializer = ({ children }) => {
  const [csrfReady, setCsrfReady] = useState(false);
  const [error, setError] = useState(null);
  const [retryCount, setRetryCount] = useState(0);
  const maxRetries = 3;

  useEffect(() => {
    const initializeCSRF = async () => {
      try {
        console.log('[App] Initializing CSRF token...');
        // First check if we already have a valid token
        const existingToken = getCSRFToken();
        
        if (!existingToken) {
          console.log('[App] No existing CSRF token found, fetching a new one...');
          await ensureCSRFToken();
          console.log('[App] CSRF token initialized successfully');
        } else {
          console.log('[App] Using existing CSRF token');
        }
        
        setCsrfReady(true);
      } catch (err) {
        console.error('[App] Failed to initialize CSRF token:', err);
        
        if (retryCount < maxRetries) {
          console.log(`[App] Retrying CSRF initialization (${retryCount + 1}/${maxRetries})...`);
          setRetryCount(prev => prev + 1);
          // Retry after a delay
          setTimeout(initializeCSRF, 1000 * (retryCount + 1));
        } else {
          console.error('[App] Max retries reached for CSRF initialization');
          setError('Failed to initialize application. Please check your internet connection and refresh the page.');
        }
      }
    };

    initializeCSRF();
  }, [retryCount]);

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen p-4 text-center bg-gray-50">
        <div className="max-w-md p-6 bg-white rounded-lg shadow-md">
          <h2 className="text-2xl font-bold text-red-600 mb-4">Initialization Error</h2>
          <p className="mb-6 text-gray-700">{error}</p>
          <div className="flex justify-center space-x-4">
            <button
              onClick={() => window.location.reload()}
              className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
            >
              Refresh Page
            </button>
            <a 
              href="/" 
              className="px-6 py-2 bg-gray-200 text-gray-800 rounded hover:bg-gray-300 transition-colors"
            >
              Go to Home
            </a>
          </div>
        </div>
      </div>
    );
  }

  if (!csrfReady) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-center p-8 bg-white rounded-lg shadow-md">
          <div className="mb-4">
            <LoadingComponent size="lg" message="Initializing application..." fullScreen={false} />
          </div>
          {retryCount > 0 && (
            <p className="text-sm text-gray-500 mt-2">
              Taking longer than expected... (Attempt {retryCount + 1}/{maxRetries + 1})
            </p>
          )}
        </div>
      </div>
    );
  }

  return children;
};

// Error fallback component
const ErrorFallback = ({ error, resetErrorBoundary }) => (
  <div className="flex flex-col items-center justify-center min-h-screen p-4 text-center">
    <h2 className="text-2xl font-bold text-red-600 mb-4">Something went wrong</h2>
    <p className="mb-4 text-gray-700">{error.message || 'An unexpected error occurred'}</p>
    <button
      onClick={resetErrorBoundary}
      className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
    >
      Try again
    </button>
  </div>
);

// 404 Not Found component
const NotFound = () => (
  <div className="flex flex-col items-center justify-center min-h-screen p-4 text-center">
    <h1 className="text-6xl font-bold text-gray-800 mb-4">404</h1>
    <h2 className="text-2xl font-semibold text-gray-700 mb-4">Page Not Found</h2>
    <p className="mb-6 text-gray-600">The page you are looking for doesn't exist or has been moved.</p>
    <a href="/" className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors">
      Go Home
    </a>
  </div>
);

// Lazy load page components with Suspense fallback
const lazyLoad = (path) => {
  const LazyComponent = lazy(() => import(`./pages/${path}`).catch(() => ({
    default: () => (
      <Box sx={{ p: 3, textAlign: 'center' }}>
        <Typography color="error">Error loading component: {path}</Typography>
      </Box>
    )
  })));
  
  return (props) => (
    <Suspense fallback={<LoadingComponent />}>
      <LazyComponent {...props} />
    </Suspense>
  );
};

// Auth Pages
const Login = lazyLoad('auth/Login');
const AdminLogin = lazyLoad('admin/AdminLogin');
const Register = lazyLoad('auth/Register');
const ForgotPassword = lazyLoad('auth/ForgotPassword');
const ResetPassword = lazyLoad('auth/ResetPassword');
const EmailVerification = lazyLoad('auth/EmailVerification');
const MultiFactorAuth = lazyLoad('auth/MultiFactorAuth');

// Public Pages
const Home = lazyLoad('Home');
const About = lazyLoad('About');
const Features = lazyLoad('Features');
const Contact = lazyLoad('Contact');
const FAQs = lazyLoad('FAQs');
const Terms = lazyLoad('Terms');
const PrivacyPolicy = lazyLoad('PrivacyPolicy');
const CookiePolicy = lazyLoad('CookiePolicy');
const FacebookDataDeletion = lazyLoad('FacebookDataDeletion');

// User Pages
const UserDashboard = lazyLoad('UserDashboard');
const Profile = lazyLoad('Profile');
const Settings = lazyLoad('Settings');
const Billing = lazyLoad('Billing');

// Admin Pages
const AdminDashboard = lazyLoad('admin/AdminDashboard');
const AdminLayout = lazyLoad('admin/layout/AdminLayout');
const AdminUserList = lazyLoad('admin/AdminUserList');

function App() {
  useEffect(() => {
    initPerformanceMonitoring();
    initFacebookSDK();
    ensureCSRFToken();
  }, []);

  // Create a wrapper component that includes AuthProvider and other context providers
  const AppProviders = ({ children }) => (
    <ErrorBoundary FallbackComponent={ErrorFallback}>
      <GoogleOAuthProvider clientId={import.meta.env.VITE_GOOGLE_CLIENT_ID}>
        <HelmetProvider>
          <ThemeProvider theme={theme}>
            <NotificationProvider>
              <ProgressProvider>
                <CssBaseline />
                {children}
              </ProgressProvider>
            </NotificationProvider>
          </ThemeProvider>
        </HelmetProvider>
      </GoogleOAuthProvider>
    </ErrorBoundary>
  );

  // Main App component with all providers and routing
  const AppContent = () => (
    <AdminThemeProvider>
      <Suspense fallback={<LoadingComponent fullScreen />}>
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={<Home />} />
          <Route path="/about" element={<About />} />
          <Route path="/features" element={<Features />} />
          <Route path="/contact" element={<Contact />} />
          <Route path="/faqs" element={<FAQs />} />
          <Route path="/terms" element={<Terms />} />
          <Route path="/privacy" element={<PrivacyPolicy />} />
          <Route path="/cookies" element={<CookiePolicy />} />
          
          {/* Auth Routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot-password" element={<ForgotPassword />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          <Route path="/verify-email" element={<EmailVerification />} />
          <Route path="/mfa" element={<MultiFactorAuth />} />
          
          {/* Protected User Routes */}
          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<UserDashboard />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/billing" element={<Billing />} />
          </Route>
          
          {/* Admin Routes */}
          <Route 
            path="/admin" 
            element={
              <AdminRoute>
                <AdminLayout />
              </AdminRoute>
            }
          >
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<AdminDashboard />} />
            <Route path="users" element={<AdminUserList />} />
          </Route>
          
          {/* 404 Route */}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Suspense>
    </AdminThemeProvider>
  );

  return (
    <Router>
      <AuthProvider>
        <AppProviders>
          <AppContent />
        </AppProviders>
      </AuthProvider>
    </Router>
  );
}

export default App;