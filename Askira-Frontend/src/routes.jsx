// src/routes.jsx
import React from 'react';
import { createBrowserRouter } from 'react-router-dom';
import Layout from './components/Layout';
import ProgressDashboard from './pages/ProgressDashboard';
import ProgressChallenges from './pages/ProgressChallenges';
import ProgressStudyReport from './pages/ProgressStudyReport';
import ProgressChallengeDetail from "./pages/ProgressChallengeDetail";
import AIChatPage from './pages/AIChatPage';

const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { path: '/', element: <ProgressDashboard /> },
      { path: '/challenges', element: <ProgressChallenges /> },
      { path: '/challenge/:id', element: <ProgressChallengeDetail /> },
      { path: '/report', element: <ProgressStudyReport /> },
      { path: '/ai-chat', element: <AIChatPage /> },
    ],
  },
]);

export default router;
