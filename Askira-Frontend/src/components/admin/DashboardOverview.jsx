import React from 'react';
import { 
    FaUsers, FaUserCheck, FaUserPlus, FaExchangeAlt, 
    FaMoneyBillWave, FaChartLine, FaRobot, FaComments,
    FaPercentage, FaCalendarAlt, FaFileAlt, FaCog
} from 'react-icons/fa';
import { Link } from 'react-router-dom';

// Reusable Components
const Section = ({ title, children, className = '' }) => (
    <div className={`bg-white rounded-xl shadow p-6 mb-6 ${className}`}>
        <h3 className="text-xl font-semibold text-gray-800 mb-4">{title}</h3>
        {children}
    </div>
);

const StatCard = ({ title, value, icon, color, className = '' }) => (
    <div className={`bg-white rounded-lg p-4 border ${className}`}>
        <div className="flex items-center justify-between">
            <div>
                <p className="text-sm font-medium text-gray-500">{title}</p>
                <p className="text-2xl font-bold text-gray-800">{value}</p>
            </div>
            <div className={`p-3 rounded-lg ${color}`}>
                {icon}
            </div>
        </div>
    </div>
);

const StatGrid = ({ children, cols = 4 }) => (
    <div className={`grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-${cols} gap-4`}>
        {children}
    </div>
);

const DashboardOverview = ({ data }) => {
    if (!data) return null;

    return (
        <div className="space-y-6">
            {/* Summary Stats */}
            <Section title="Dashboard Overview">
                <StatGrid cols={4}>
                    <StatCard 
                        title="Total Users" 
                        value={data.users.total} 
                        icon={<FaUsers className="text-blue-500 text-xl" />}
                        color="bg-blue-50"
                    />
                    <StatCard 
                        title="Active Users" 
                        value={data.users.active} 
                        icon={<FaUserCheck className="text-green-500 text-xl" />}
                        color="bg-green-50"
                    />
                    <StatCard 
                        title="New Users (30d)" 
                        value={data.users.new_month} 
                        icon={<FaUserPlus className="text-purple-500 text-xl" />}
                        color="bg-purple-50"
                    />
                    <StatCard 
                        title="Free vs Paid" 
                        value={`${data.users.free} / ${data.users.paid}`} 
                        icon={<FaExchangeAlt className="text-orange-500 text-xl" />}
                        color="bg-orange-50"
                    />
                </StatGrid>
            </Section>

            {/* Subscription Stats */}
            <Section title="Subscription Analytics">
                <StatGrid cols={3}>
                    <StatCard 
                        title="Active Subscriptions" 
                        value={data.subscriptions.active} 
                        icon={<FaMoneyBillWave className="text-green-500 text-xl" />}
                        color="bg-green-50"
                    />
                    <StatCard 
                        title="Monthly Revenue" 
                        value={`$${data.revenue.monthly?.toLocaleString() || '0'}`} 
                        icon={<FaChartLine className="text-blue-500 text-xl" />}
                        color="bg-blue-50"
                    />
                    <StatCard 
                        title="Avg. Revenue/User" 
                        value={`$${data.subscriptions.breakdown?.metrics?.arpu?.toFixed(2) || '0.00'}`} 
                        icon={<FaUsers className="text-purple-500 text-xl" />}
                        color="bg-purple-50"
                    />
                </StatGrid>
                
                <div className="mt-6">
                    <h4 className="text-md font-medium text-gray-700 mb-3">Subscription Growth (30d)</h4>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <StatCard 
                            title="New" 
                            value={data.subscriptions.summary_30_days.new} 
                            className="text-center"
                        />
                        <StatCard 
                            title="Canceled" 
                            value={data.subscriptions.summary_30_days.canceled} 
                            className="text-center"
                        />
                        <StatCard 
                            title="Net Growth" 
                            value={data.subscriptions.summary_30_days.net_growth} 
                            className="text-center"
                        />
                    </div>
                </div>
            </Section>

            {/* AI Usage */}
            <Section title="AI Chat Usage">
                <StatGrid cols={4}>
                    <StatCard 
                        title="Total Messages" 
                        value={data.ai_usage.total_messages?.toLocaleString() || '0'} 
                        icon={<FaComments className="text-blue-500 text-xl" />}
                        color="bg-blue-50"
                    />
                    <StatCard 
                        title="Total Sessions" 
                        value={data.ai_usage.total_sessions?.toLocaleString() || '0'} 
                        icon={<FaRobot className="text-purple-500 text-xl" />}
                        color="bg-purple-50"
                    />
                    <StatCard 
                        title="Avg. Msgs/Session" 
                        value={data.ai_usage.avg_messages_per_session?.toFixed(1) || '0.0'} 
                        icon={<FaChartLine className="text-green-500 text-xl" />}
                        color="bg-green-50"
                    />
                    <StatCard 
                        title="Active Users" 
                        value={data.ai_usage.active_chat_users?.toLocaleString() || '0'} 
                        icon={<FaUserCheck className="text-orange-500 text-xl" />}
                        color="bg-orange-50"
                    />
                </StatGrid>
            </Section>

            {/* User Engagement */}
            <Section title="User Engagement">
                <StatGrid cols={3}>
                    <StatCard 
                        title="Daily Active Users" 
                        value={data.user_engagement.daily_active_users?.toLocaleString() || '0'} 
                        icon={<FaUsers className="text-blue-500 text-xl" />}
                        color="bg-blue-50"
                    />
                    <StatCard 
                        title="Avg. Session" 
                        value={`${data.user_engagement.avg_session_duration || '0'}m`} 
                        icon={<FaCalendarAlt className="text-purple-500 text-xl" />}
                        color="bg-purple-50"
                    />
                    <StatCard 
                        title="Retention (7d)" 
                        value={`${data.user_engagement.retention?.weekly_rate?.toFixed(1) || '0.0'}%`} 
                        icon={<FaPercentage className="text-green-500 text-xl" />}
                        color="bg-green-50"
                    />
                </StatGrid>
            </Section>

            {/* Quick Actions */}
            <Section title="Quick Actions">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                    <Link 
                        to="/admin/users" 
                        className="p-4 border rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-3"
                    >
                        <FaUsers className="text-blue-500 text-xl" />
                        <span>Manage Users</span>
                    </Link>
                    <Link 
                        to="/admin/subscriptions" 
                        className="p-4 border rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-3"
                    >
                        <FaMoneyBillWave className="text-green-500 text-xl" />
                        <span>View Subscriptions</span>
                    </Link>
                    <Link 
                        to="/admin/reports" 
                        className="p-4 border rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-3"
                    >
                        <FaFileAlt className="text-purple-500 text-xl" />
                        <span>Generate Reports</span>
                    </Link>
                    <Link 
                        to="/admin/settings" 
                        className="p-4 border rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-3"
                    >
                        <FaCog className="text-orange-500 text-xl" />
                        <span>Settings</span>
                    </Link>
                </div>
            </Section>
        </div>
    );
};

export default DashboardOverview;
