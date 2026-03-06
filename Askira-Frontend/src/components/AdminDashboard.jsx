import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';

// Project imports
import DashboardLayout from '../layout/Dashboard';
import DefaultPages from '../views/navigation/dashboard/Default';

// Styles
import '../assets/scss/index.scss';
import '../assets/scss/global.scss';

function AdminDashboard() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<DashboardLayout />}>
          <Route index element={<DefaultPages />} />
          {/* Add more routes as needed */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Router>
  );
}

export default AdminDashboard;
