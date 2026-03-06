import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

// Component to protect routes that require admin access
function AdminRoute() {
  const { role, loading } = useAuth();

  console.log("Role:", role);

  // If still loading, show nothing or a loading spinner
  if (loading) {
    return <div className="flex justify-center items-center h-screen">Loading...</div>;
  }

  // If not authenticated, redirect to admin login page
  if (!role) {
    return <Navigate to="/admin/login" />;
  }

  // If authenticated but not an admin, redirect to dashboard
  if (role !== 'admin') {
    return <Navigate to="/admin/dashboard" />;
  }

  // If authenticated and admin, render the child routes
  return <Outlet />;
}

export default AdminRoute;
