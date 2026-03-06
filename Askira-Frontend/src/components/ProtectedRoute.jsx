import React from 'react';
import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

// Component to protect routes that require authentication
function ProtectedRoute({ adminOnly = false }) {
  const { currentUser, role, loading, isAuthenticated } = useAuth();
  const location = useLocation();

  // If still loading, show nothing or a loading spinner
  if (loading) {
    return <div className="flex justify-center items-center h-screen">Loading...</div>;
  }

  // If not authenticated, redirect to login page
  if (!isAuthenticated()) {
    // Store the attempted URL for redirecting after login
    const redirectTo = encodeURIComponent(location.pathname + location.search);
    const loginPath = adminOnly ? '/admin/login' : '/login';
    return <Navigate to={`${loginPath}?redirect=${redirectTo}`} replace />;
  }

  // Check for admin role if required
  if (adminOnly && role !== 'admin') {
    return <Navigate to="/unauthorized" replace />;
  }

  // If authenticated and has required role, render the child routes
  return <Outlet />;
}

export default ProtectedRoute;