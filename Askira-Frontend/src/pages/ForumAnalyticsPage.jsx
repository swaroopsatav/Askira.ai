import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import { Bar, Pie, Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

function ForumAnalyticsPage() {
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const { showNotification } = useNotification();
  
  const [analytics, setAnalytics] = useState(null);
  const [timeRange, setTimeRange] = useState(30);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Check if user is admin
  useEffect(() => {
    if (currentUser && currentUser.role !== 'admin') {
      showNotification('You do not have permission to access this page', 'error');
      navigate('/forum');
    }
  }, [currentUser, navigate, showNotification]);

  // Fetch analytics data
  useEffect(() => {
    const fetchAnalytics = async () => {
      if (!currentUser || currentUser.role !== 'admin') return;
      
      setLoading(true);
      try {
        const response = await forumAPI.getAnalytics(timeRange);
        setAnalytics(response.data);
        setLoading(false);
      } catch (err) {
        setError('Failed to load analytics data');
        setLoading(false);
        console.error(err);
      }
    };

    fetchAnalytics();
  }, [timeRange, currentUser]);

  // Redirect if user is not logged in
  useEffect(() => {
    if (!currentUser) {
      navigate('/login', { state: { from: '/forum/analytics' } });
    }
  }, [currentUser, navigate]);

  const handleTimeRangeChange = (days) => {
    setTimeRange(days);
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  // Prepare chart data
  const prepareThreadsByCategoryData = () => {
    if (!analytics || !analytics.threads_by_category) return null;
    
    const labels = analytics.threads_by_category.map(item => item.category__name || 'Uncategorized');
    const data = analytics.threads_by_category.map(item => item.count);
    
    return {
      labels,
      datasets: [
        {
          label: 'Threads by Category',
          data,
          backgroundColor: [
            'rgba(255, 99, 132, 0.6)',
            'rgba(54, 162, 235, 0.6)',
            'rgba(255, 206, 86, 0.6)',
            'rgba(75, 192, 192, 0.6)',
            'rgba(153, 102, 255, 0.6)',
          ],
          borderColor: [
            'rgba(255, 99, 132, 1)',
            'rgba(54, 162, 235, 1)',
            'rgba(255, 206, 86, 1)',
            'rgba(75, 192, 192, 1)',
            'rgba(153, 102, 255, 1)',
          ],
          borderWidth: 1,
        },
      ],
    };
  };

  const prepareEngagementData = () => {
    if (!analytics) return null;
    
    return {
      labels: ['Threads', 'Replies', 'Thread Likes', 'Reply Likes', 'Views'],
      datasets: [
        {
          label: 'Forum Engagement',
          data: [
            analytics.threads_count,
            analytics.replies_count,
            analytics.thread_likes_count,
            analytics.reply_likes_count,
            analytics.total_views,
          ],
          backgroundColor: 'rgba(75, 192, 192, 0.6)',
          borderColor: 'rgba(75, 192, 192, 1)',
          borderWidth: 1,
        },
      ],
    };
  };

  const prepareModerationData = () => {
    if (!analytics) return null;
    
    return {
      labels: ['Pending/Reviewed', 'Resolved/Dismissed'],
      datasets: [
        {
          label: 'Report Status',
          data: [
            analytics.reports_count - analytics.resolved_reports_count,
            analytics.resolved_reports_count,
          ],
          backgroundColor: [
            'rgba(255, 206, 86, 0.6)',
            'rgba(75, 192, 192, 0.6)',
          ],
          borderColor: [
            'rgba(255, 206, 86, 1)',
            'rgba(75, 192, 192, 1)',
          ],
          borderWidth: 1,
        },
      ],
    };
  };

  return (
    <div className="container mx-auto py-8 px-4">
      <div className="mb-4">
        <Link to="/forum" className="text-indigo-600 hover:text-indigo-800">
          &larr; Back to Forum
        </Link>
      </div>

      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Forum Analytics</h1>
        <div className="flex space-x-2">
          <button
            onClick={() => handleTimeRangeChange(7)}
            className={`px-3 py-1 rounded ${
              timeRange === 7
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            7 Days
          </button>
          <button
            onClick={() => handleTimeRangeChange(30)}
            className={`px-3 py-1 rounded ${
              timeRange === 30
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            30 Days
          </button>
          <button
            onClick={() => handleTimeRangeChange(90)}
            className={`px-3 py-1 rounded ${
              timeRange === 90
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            90 Days
          </button>
        </div>
      </div>
      
      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}
      
      {analytics && (
        <div className="space-y-8">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-2">Total Threads</h3>
              <p className="text-3xl font-bold text-indigo-600">{analytics.threads_count}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-2">Total Replies</h3>
              <p className="text-3xl font-bold text-indigo-600">{analytics.replies_count}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-2">Total Likes</h3>
              <p className="text-3xl font-bold text-indigo-600">{analytics.total_likes}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-2">Total Views</h3>
              <p className="text-3xl font-bold text-indigo-600">{analytics.total_views}</p>
            </div>
          </div>
          
          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Threads by Category</h3>
              {prepareThreadsByCategoryData() && (
                <Pie data={prepareThreadsByCategoryData()} />
              )}
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Forum Engagement</h3>
              {prepareEngagementData() && (
                <Bar data={prepareEngagementData()} />
              )}
            </div>
          </div>
          
          {/* Moderation Stats */}
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-lg font-semibold text-gray-700 mb-4">Moderation Statistics</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-md font-medium text-gray-600 mb-2">Reports Status</h4>
                {prepareModerationData() && (
                  <Pie data={prepareModerationData()} />
                )}
              </div>
              <div>
                <h4 className="text-md font-medium text-gray-600 mb-2">Reports Summary</h4>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total Reports:</span>
                    <span className="font-semibold">{analytics.reports_count}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Resolved Reports:</span>
                    <span className="font-semibold">{analytics.resolved_reports_count}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Resolution Rate:</span>
                    <span className="font-semibold">
                      {analytics.reports_count > 0
                        ? `${Math.round((analytics.resolved_reports_count / analytics.reports_count) * 100)}%`
                        : 'N/A'}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          {/* Top Content */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Most Active Threads</h3>
              {analytics.most_active_threads.length > 0 ? (
                <ul className="space-y-3">
                  {analytics.most_active_threads.map(thread => (
                    <li key={thread.id} className="border-b pb-2">
                      <Link to={`/forum/thread/${thread.id}`} className="text-indigo-600 hover:text-indigo-800 font-medium">
                        {thread.title}
                      </Link>
                      <div className="text-sm text-gray-500 mt-1">
                        <span>{thread.replies_count} replies</span>
                        <span className="mx-2">•</span>
                        <span>by {thread.author}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No active threads found.</p>
              )}
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Most Viewed Threads</h3>
              {analytics.most_viewed_threads.length > 0 ? (
                <ul className="space-y-3">
                  {analytics.most_viewed_threads.map(thread => (
                    <li key={thread.id} className="border-b pb-2">
                      <Link to={`/forum/thread/${thread.id}`} className="text-indigo-600 hover:text-indigo-800 font-medium">
                        {thread.title}
                      </Link>
                      <div className="text-sm text-gray-500 mt-1">
                        <span>{thread.views_count} views</span>
                        <span className="mx-2">•</span>
                        <span>by {thread.author}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No viewed threads found.</p>
              )}
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700 mb-4">Most Liked Threads</h3>
              {analytics.most_liked_threads.length > 0 ? (
                <ul className="space-y-3">
                  {analytics.most_liked_threads.map(thread => (
                    <li key={thread.id} className="border-b pb-2">
                      <Link to={`/forum/thread/${thread.id}`} className="text-indigo-600 hover:text-indigo-800 font-medium">
                        {thread.title}
                      </Link>
                      <div className="text-sm text-gray-500 mt-1">
                        <span>{thread.likes_count} likes</span>
                        <span className="mx-2">•</span>
                        <span>by {thread.author}</span>
                      </div>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-500">No liked threads found.</p>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ForumAnalyticsPage;