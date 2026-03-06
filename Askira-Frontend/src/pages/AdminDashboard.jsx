// src/pages/AdminDashboard.jsx

import { useState, useEffect } from "react";
import {
  FaUsers, FaUserCheck, FaUserPlus, FaExchangeAlt,
  FaMoneyBillWave, FaChartLine, FaRobot, FaComments,
  FaPercentage, FaCalendarAlt, FaFileAlt, FaCog, FaTachometerAlt
} from "react-icons/fa";
import { Link, useLocation } from "react-router-dom";
import adminAPI from "../services/adminAPI";
import DashboardOverview from "../components/admin/DashboardOverview";

// Reusable Components
const Section = ({ title, children, className = '' }) => (
  <div className={`bg-white rounded-xl shadow p-6 mb-6 ${className}`}>
    <h3 className="text-xl font-semibold text-gray-800 mb-4">{title}</h3>
    {children}
  </div>
);

const TabButton = ({ active, onClick, children }) => (
  <button
    onClick={onClick}
    className={`px-4 py-2 font-medium text-sm rounded-t-lg transition-colors ${
      active
        ? 'bg-white text-blue-600 border-t-2 border-blue-600'
        : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
    }`}
  >
    {children}
  </button>
);

const AdminDashboard = () => {
  const [dashboardData, setDashboardData] = useState({
    users: { total: 0, active: 0, free: 0, paid: 0, new_month: 0, new_week: 0 },
    subscriptions: {
      active: 0,
      summary_30_days: { new: 0, canceled: 0, net_growth: 0 },
      breakdown: { metrics: { arpu: 0 } }
    },
    revenue: { monthly: 0, total: 0 },
    ai_usage: { total_messages: 0, total_sessions: 0, avg_messages_per_session: 0, active_chat_users: 0 },
    user_engagement: { daily_active_users: 0, avg_session_duration: 0, retention: { weekly_rate: 0 } }
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");
  const location = useLocation();

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await adminAPI.getDashboardData();
      const data = response.data;

      const mappedData = {
        users: {
          total: data.users?.total || 0,
          active: data.users?.active || 0,
          free: data.users?.free || 0,
          paid: data.users?.paid || 0,
          new_month: data.users?.new_month || 0,
          new_week: data.users?.new_week || 0,
        },
        subscriptions: {
          active: data.subscriptions?.active || 0,
          summary_30_days: {
            new: data.subscriptions?.summary_30_days?.new || 0,
            canceled: data.subscriptions?.summary_30_days?.canceled || 0,
            net_growth: data.subscriptions?.summary_30_days?.net_growth || 0
          },
          breakdown: {
            metrics: {
              arpu: data.subscriptions?.breakdown?.metrics?.arpu || 0,
              retention_rate: data.subscriptions?.breakdown?.metrics?.retention_rate || 0,
              churn_rate: data.subscriptions?.breakdown?.metrics?.churn_rate || 0,
              trial_conversion_rate: data.subscriptions?.breakdown?.metrics?.trial_conversion_rate || 0,
              ltv: data.subscriptions?.breakdown?.metrics?.ltv || 0
            }
          }
        },
        revenue: {
          monthly: data.revenue?.monthly || 0,
          total: data.revenue?.total || 0
        },
        ai_usage: {
          total_messages: 0,
          total_sessions: 0,
          avg_messages_per_session: 0,
          active_chat_users: 0
        },
        user_engagement: {
          daily_active_users: 0,
          avg_session_duration: 0,
          retention: {
            weekly_rate: 0
          }
        }
      };

      setDashboardData(mappedData);
    } catch (err) {
      console.error(err);
      setError("Failed to load dashboard data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  useEffect(() => {
    const path = location.pathname;
    if (path.includes("users")) setActiveTab("users");
    else if (path.includes("subscriptions")) setActiveTab("subscriptions");
    else if (path.includes("ai-usage")) setActiveTab("ai-usage");
    else if (path.includes("engagement")) setActiveTab("engagement");
    else if (path.includes("revenue")) setActiveTab("revenue");
    else setActiveTab("overview");
  }, [location]);

  const renderTabContent = () => {
    switch (activeTab) {
      case "overview":
        return <DashboardOverview data={dashboardData} />;
      case "users":
        return <Section title="User Management"><p>User content...</p></Section>;
      case "subscriptions":
        return <Section title="Subscription Management"><p>Subscription content...</p></Section>;
      case "ai-usage":
        return <Section title="AI Usage"><p>AI usage analytics content...</p></Section>;
      case "engagement":
        return <Section title="User Engagement"><p>User engagement content...</p></Section>;
      case "revenue":
        return <Section title="Revenue"><p>Revenue data...</p></Section>;
      default:
        return <DashboardOverview data={dashboardData} />;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-center">
          <div className="animate-spin h-12 w-12 border-t-2 border-b-2 border-blue-500 rounded-full mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto p-8">
        <div className="bg-red-50 border-l-4 border-red-400 p-4">
          <h3 className="text-sm font-medium text-red-800">Error</h3>
          <p className="text-sm text-red-700">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-6 px-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
          <div className="space-x-2">
            <button className="px-4 py-2 border bg-white text-sm text-gray-700 hover:bg-gray-100">
              <FaCalendarAlt className="inline-block mr-2" />
              Last 30 Days
            </button>
            <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 text-sm">
              Export
            </button>
          </div>
        </div>
        <div className="border-b border-gray-200 mt-2 px-4">
          <nav className="flex space-x-6">
            <TabButton active={activeTab === "overview"} onClick={() => setActiveTab("overview")}><FaTachometerAlt className="mr-2" />Overview</TabButton>
            <TabButton active={activeTab === "users"} onClick={() => setActiveTab("users")}><FaUsers className="mr-2" />Users</TabButton>
            <TabButton active={activeTab === "subscriptions"} onClick={() => setActiveTab("subscriptions")}><FaMoneyBillWave className="mr-2" />Subscriptions</TabButton>
            <TabButton active={activeTab === "ai-usage"} onClick={() => setActiveTab("ai-usage")}><FaRobot className="mr-2" />AI Usage</TabButton>
            <TabButton active={activeTab === "engagement"} onClick={() => setActiveTab("engagement")}><FaChartLine className="mr-2" />Engagement</TabButton>
            <TabButton active={activeTab === "revenue"} onClick={() => setActiveTab("revenue")}><FaMoneyBillWave className="mr-2" />Revenue</TabButton>
          </nav>
        </div>
      </header>
      <main className="max-w-7xl mx-auto py-6 px-4">
        {renderTabContent()}
      </main>
    </div>
  );
};

export default AdminDashboard;
