// src/AdminRoutes.jsx

import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import DashboardLayout from "./Admin Dashboard/src/layout/Dashboard";
import AdminDashboard from "./pages/AdminDashboard"; // This is your custom merged dashboard

const AdminRoutes = () => (
  <Routes>
    <Route path="/" element={<DashboardLayout />}>
      <Route index element={<AdminDashboard />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Route>
  </Routes>
);

export default AdminRoutes;
