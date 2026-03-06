import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useProgress } from '../contexts/ProgressContext';
import { Sun, Moon, Target, MessageCircle, Trophy, BookOpen, Clock, Calendar, Award, BarChart, PieChart, TrendingUp, TrendingDown, Flame, Star, RefreshCw, ChevronRight } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import subscriptionAPI from '../services/subscriptionAPI';
import { Bar, Doughnut } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement } from 'chart.js';
import Sidebar from '../components/Sidebar';

// Register ChartJS components
ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement);

function UserDashboard() {
  const { currentUser, token, logout } = useAuth();
  const { activeChallenges, report, loading: progressLoading } = useProgress();
  const [darkMode, setDarkMode] = useState(false);
  const [subscription, setSubscription] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    logout()
      .then(() => navigate('/login'))
      .catch(() => navigate('/login'));
  };
  
  // Initialize stats with default values
  const [stats, setStats] = useState({
    today: { sessions_count: 0, minutes: 0 },
    week: { 
      daily_stats: [],
      most_productive_day: { day_name: 'None', minutes: 0 },
      streak: 0,
      sessions_count: 0,
      minutes: 0
    },
    weekly_insight: {
      summary: '',
      recommendations: [],
      time_change_pct: 0,
      sessions_change_pct: 0
    }
  });
  
  // Update stats when report changes
  useEffect(() => {
    if (report) {
      setStats(prevStats => ({
        ...prevStats,
        today: report.today || { sessions_count: 0, minutes: 0 },
        week: {
          ...prevStats.week,
          ...(report.week || {}),
          daily_stats: report.week?.daily_stats || [],
          most_productive_day: report.week?.most_productive_day || { day_name: 'None', minutes: 0 },
          streak: report.week?.streak || 0,
          sessions_count: report.week?.sessions_count || 0,
          minutes: report.week?.minutes || 0
        },
        weekly_insight: report.weekly_insight || {
          summary: '',
          recommendations: [],
          time_change_pct: 0,
          sessions_change_pct: 0
        }
      }));
    }
  }, [report]);

  useEffect(() => {
    const fetchSubscription = async () => {
      if (!currentUser) return;

      try {
        const response = await subscriptionAPI.getCurrentSubscription();
        setSubscription(response.data);
      } catch (err) {
        // It's okay if the user doesn't have a subscription
        if (err.response && err.response.status !== 404) {
          setError('Failed to load subscription information');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchSubscription();
  }, [currentUser]);

  const handleRefresh = async () => {
    setRefreshing(true);
    try {
      // Re-fetch subscription and progress data
      await Promise.all([
        subscriptionAPI.getCurrentSubscription().then(res => setSubscription(res.data)),
        // Assuming useProgress has a refetch method
        typeof stats.refetch === 'function' && stats.refetch(),
      ]);
    } catch (err) {
      setError('Failed to refresh dashboard data');
    } finally {
      setRefreshing(false);
    }
  };

  const handleDownloadData = async () => {
    setDownloading(true);
    try {
      const response = await fetch('/api/users/download-data/', {
        method: 'GET',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error('Failed to download data');
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'askira_user_data.zip';
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      alert('Your data download has started.');
    } catch (err) {
      alert('Failed to download your data. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  const handleRequestDeletion = async () => {
    if (!window.confirm('Are you sure you want to request deletion of your account and all data? This action is irreversible.')) return;
    setDeleting(true);
    try {
      const response = await fetch('/api/users/request-deletion/', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error('Failed to request deletion');
      alert('Your deletion request has been submitted. You will receive an email confirmation.');
    } catch (err) {
      alert('Failed to request deletion. Please try again.');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className={`${darkMode ? "dark" : ""} bg-gray-100 dark:bg-gray-900 min-h-screen`}>
      {/* Header Navigation */}
      <header id="masthead" className="fixed-top">
        <nav className="navbar navbar-expand-lg bg-body-tertiary pt-0 pb-0 border border-start-0 border-end-0 border-top-0" aria-label="Main navigation">
          <div className="container">
            <button 
              onClick={() => setSidebarOpen(true)} 
              className="nav-btn d-flex d-md-flex d-lg-none btn btn-link p-0 border-0" 
              aria-label="Open sidebar menu"
              aria-expanded={sidebarOpen}
            >
              <img src="/img/nav-btn.png" alt="Navigation" />
            </button>

            <Link to="/" className="navbar-brand pt-3 pb-3 m-0" aria-label="Askira Home">
              <img src="/img/brand.png" alt="Askira" />
            </Link>

            <div className="d-none d-lg-block" id="navbarNavDropdown">
              <ul className="navbar-nav ms-auto">
                <li className="nav-item">
                  <Link to="/" className="nav-link">Home</Link>
                </li>
                <li className="nav-item">
                  <Link to="/progress/dashboard" className="nav-link">Progress Tracking</Link>
                </li>
                <li className="nav-item">
                  <Link to="/subscription" className="nav-link">Manage Subscriptions</Link>
                </li>
                <li className="nav-item dropdown">
                  <a className="nav-link dropdown-toggle" href="#" id="aiChatDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                    AI Chat Tool
                  </a>
                  <ul className="dropdown-menu" aria-labelledby="aiChatDropdown">
                    <li><Link to="/gemini-chat" className="dropdown-item">Gemini AI</Link></li>
                    <li><Link to="/ai-chat" className="dropdown-item">OpenAI</Link></li>
                  </ul>
                </li>
                <li className="nav-item">
                  <Link to="/forum" className="nav-link">Community</Link>
                </li>
                <li className="nav-item">
                  <Link to="/dashboard" className="nav-link active">User Dashboard</Link>
                </li>
                {currentUser?.role === 'student' && (
                  <li className="nav-item">
                    <Link to="/student" className="nav-link bg-light">Student Section</Link>
                  </li>
                )}
              </ul>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setDarkMode(!darkMode)}
                className="p-2 rounded-full bg-gray-200 dark:bg-gray-700"
                aria-label={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              >
                {darkMode ? <Sun size={20} className="text-yellow-500" /> : <Moon size={20} className="text-gray-900" />}
              </button>
              <button onClick={handleLogout} className="btn btn-gradient mw-100 w-100">
                Logout
              </button>
            </div>
          </div>
        </nav>
      </header>

      {/* Sidebar */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      {/* Main Content */}
      <div className="pt-24">

      <div className="container mx-auto py-24 px-4">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Dashboard</h2>
          <div className="flex items-center space-x-4">
            {currentUser && (
              <p className="text-gray-700 dark:text-gray-300">
                Welcome back, <span className="font-semibold">{currentUser.email}</span>
              </p>
            )}
            <button
              onClick={handleRefresh}
              className="ml-4 flex items-center px-3 py-1.5 bg-gray-200 dark:bg-gray-700 rounded hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
              aria-label="Refresh dashboard data"
              disabled={refreshing}
            >
              <RefreshCw className={`h-5 w-5 mr-1 ${refreshing ? 'animate-spin' : ''}`} />
              {refreshing ? 'Refreshing...' : 'Refresh'}
            </button>
          </div>
        </div>

        <div className="flex justify-end gap-4 mb-6">
          <button
            onClick={handleDownloadData}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
            disabled={downloading}
          >
            {downloading ? 'Downloading...' : 'Download My Data'}
          </button>
          <button
            onClick={handleRequestDeletion}
            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 disabled:opacity-50"
            disabled={deleting}
          >
            {deleting ? 'Requesting...' : 'Request Account Deletion'}
          </button>
        </div>

        {/* Dashboard Grid Layout */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">

          {/* Study Goals Section */}
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-md col-span-1">
            <div className="flex items-center mb-4">
              <Target className="h-6 w-6 text-indigo-600 dark:text-indigo-400 mr-2" />
              <h3 className="font-bold text-gray-900 dark:text-gray-100">Study Goals</h3>
            </div>

            {progressLoading ? (
              <p className="text-gray-700 dark:text-gray-200">Loading study goals...</p>
            ) : activeChallenges && activeChallenges.length > 0 ? (
              <div className="space-y-4">
                {/* Featured Challenge with Doughnut Chart */}
                {activeChallenges.length > 0 && (
                  <div className="p-4 bg-indigo-50 dark:bg-indigo-900/30 rounded border border-indigo-100 dark:border-indigo-800">
                    <h4 className="font-medium text-indigo-800 dark:text-indigo-300 mb-2">{activeChallenges[0].title}</h4>
                    <div className="flex flex-col items-center">
                      <div className="w-32 h-32 mb-2">
                        <Doughnut
                          data={{
                            labels: ['Completed', 'Remaining'],
                            datasets: [
                              {
                                data: [
                                  activeChallenges[0].hours_completed, 
                                  Math.max(0, activeChallenges[0].target_hours - activeChallenges[0].hours_completed)
                                ],
                                backgroundColor: [
                                  darkMode ? 'rgba(79, 70, 229, 0.8)' : 'rgba(79, 70, 229, 0.7)', // indigo-600
                                  darkMode ? 'rgba(79, 70, 229, 0.2)' : 'rgba(224, 231, 255, 0.7)', // indigo-100
                                ],
                                borderColor: [
                                  darkMode ? 'rgba(99, 102, 241, 1)' : 'rgba(67, 56, 202, 1)', // indigo-500/indigo-700
                                  darkMode ? 'rgba(99, 102, 241, 0.3)' : 'rgba(224, 231, 255, 1)', // indigo-100
                                ],
                                borderWidth: 1,
                                cutout: '70%',
                              }
                            ]
                          }}
                          options={{
                            responsive: true,
                            maintainAspectRatio: true,
                            plugins: {
                              legend: {
                                display: false
                              },
                              tooltip: {
                                callbacks: {
                                  label: function(context) {
                                    const label = context.label;
                                    const value = context.raw;
                                    return `${label}: ${value} hours`;
                                  }
                                }
                              }
                            }
                          }}
                        />
                      </div>
                      <div className="text-center">
                        <p className="text-xl font-bold text-indigo-600 dark:text-indigo-400">
                          {Math.round((activeChallenges[0].hours_completed / activeChallenges[0].target_hours) * 100)}%
                        </p>
                        <p className="text-sm text-gray-600 dark:text-gray-400">
                          {activeChallenges[0].hours_completed} / {activeChallenges[0].target_hours} hours
                        </p>
                      </div>
                      <div className="mt-2 flex items-center text-xs text-gray-500 dark:text-gray-400">
                        <Calendar className="h-3 w-3 mr-1" />
                        <span>
                          {activeChallenges[0].end_date ? `Ends on ${new Date(activeChallenges[0].end_date).toLocaleDateString()}` : 'No end date'}
                        </span>
                      </div>
                    </div>
                  </div>
                )}

                {/* Other Challenges */}
                {activeChallenges.slice(1).map(challenge => (
                  <div key={challenge.id} className="p-3 bg-indigo-50 dark:bg-indigo-900/30 rounded border border-indigo-100 dark:border-indigo-800">
                    <h4 className="font-medium text-indigo-800 dark:text-indigo-300">{challenge.title}</h4>
                    <div className="mt-2">
                      <div className="flex justify-between text-sm mb-1">
                        <span className="text-gray-600 dark:text-gray-400">Progress</span>
                        <span className="text-indigo-600 dark:text-indigo-400">
                          {challenge.hours_completed} / {challenge.target_hours} hours
                        </span>
                      </div>
                      <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                        <div 
                          className="bg-indigo-600 dark:bg-indigo-500 h-2 rounded-full" 
                          style={{ width: `${Math.min(100, (challenge.hours_completed / challenge.target_hours) * 100)}%` }}
                        ></div>
                      </div>
                    </div>
                    <div className="mt-2 flex items-center text-xs text-gray-500 dark:text-gray-400">
                      <Calendar className="h-3 w-3 mr-1" />
                      <span>
                        {challenge.end_date ? `Ends on ${new Date(challenge.end_date).toLocaleDateString()}` : 'No end date'}
                      </span>
                    </div>
                  </div>
                ))}
                <Link 
                  to="/progress/challenges" 
                  className="mt-2 inline-flex items-center text-sm text-indigo-600 dark:text-indigo-400 hover:text-indigo-800 dark:hover:text-indigo-300"
                >
                  View all goals <svg className="ml-1 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" /></svg>
                </Link>
              </div>
            ) : (
              <div>
                <p className="text-gray-700 dark:text-gray-300 mb-4">You don't have any active study goals.</p>
                <Link 
                  to="/progress/challenges" 
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Create a Goal
                </Link>
              </div>
            )}
          </div>

          {/* Chat Limits Section */}
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-md col-span-1">
            <div className="flex items-center mb-4">
              <MessageCircle className="h-6 w-6 text-blue-600 dark:text-blue-400 mr-2" />
              <h3 className="font-bold text-gray-900 dark:text-gray-100">Chat Limits</h3>
            </div>

            {loading ? (
              <p className="text-gray-700 dark:text-gray-200">Loading chat limits...</p>
            ) : error ? (
              <p className="text-red-500">{error}</p>
            ) : subscription && subscription.plan ? (
              <div>
                <div className="p-4 bg-blue-50 dark:bg-blue-900/30 rounded border border-blue-100 dark:border-blue-800">
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-gray-700 dark:text-gray-300">Messages Used</span>
                    <span className="font-medium text-blue-700 dark:text-blue-300">
                      {subscription.chat_messages_used} / {subscription.plan.chat_messages_limit}
                    </span>
                  </div>
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-gray-700 dark:text-gray-300">Remaining Messages</span>
                    <span className="font-medium text-green-700 dark:text-green-300">
                      {subscription.plan.chat_messages_limit - subscription.chat_messages_used}
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2.5 mb-4">
                    <div 
                      className="bg-blue-600 dark:bg-blue-500 h-2.5 rounded-full" 
                      style={{ width: `${Math.min(100, (subscription.chat_messages_used / subscription.plan.chat_messages_limit) * 100)}%` }}
                    ></div>
                  </div>

                  <div className="mt-3 flex justify-between text-sm">
                    <div className="flex items-center">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 dark:bg-blue-800 dark:text-blue-100">
                        {subscription.plan.name}
                      </span>
                    </div>
                    {subscription.current_period_end && (
                      <span className="text-gray-600 dark:text-gray-400">
                        Resets: {new Date(subscription.current_period_end).toLocaleDateString()}
                      </span>
                    )}
                  </div>
                </div>

                <div className="mt-4">
                  <Link 
                    to="/subscription" 
                    className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                  >
                    {subscription.status === 'active' ? 'Manage Plan' : 'Upgrade Plan'}
                  </Link>
                </div>
              </div>
            ) : (
              <div>
                <p className="text-gray-700 dark:text-gray-300 mb-4">You don't have an active subscription or your subscription plan is missing.</p>
                <Link 
                  to="/subscription" 
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                >
                  View Plans
                </Link>
              </div>
            )}
          </div>

          {/* Achievements Section */}
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-md col-span-1">
            <div className="flex items-center mb-4">
              <Trophy className="h-6 w-6 text-yellow-600 dark:text-yellow-400 mr-2" />
              <h3 className="font-bold text-gray-900 dark:text-gray-100">Achievements</h3>
            </div>

            <div className="space-y-3">
              {(!report?.achievements || report.achievements.length === 0) ? (
                <div className="text-center py-4">
                  <p className="text-gray-500 dark:text-gray-400">No achievements yet. Keep studying to earn badges!</p>
                  <Link 
                    to="/progress/challenges" 
                    className="mt-2 inline-flex items-center text-sm text-indigo-600 dark:text-indigo-400 hover:text-indigo-800 dark:hover:text-indigo-300"
                  >
                    View Challenges <svg className="ml-1 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" /></svg>
                  </Link>
                </div>
              ) : (
                report.achievements.map(achievement => {
                // Determine which icon to use based on the achievement's icon property
                let AchievementIcon;
                switch(achievement.icon) {
                  case 'BookOpen': AchievementIcon = BookOpen; break;
                  case 'Award': AchievementIcon = Award; break;
                  case 'Target': AchievementIcon = Target; break;
                  case 'MessageCircle': AchievementIcon = MessageCircle; break;
                  case 'Clock': AchievementIcon = Clock; break;
                  default: AchievementIcon = Trophy;
                }

                return (
                  <div 
                    key={achievement.id} 
                    className={`flex items-start p-3 rounded ${
                      achievement.earned 
                        ? 'bg-yellow-50 dark:bg-yellow-900/30 border border-yellow-100 dark:border-yellow-800' 
                        : 'bg-gray-100 dark:bg-gray-700/50 border border-gray-200 dark:border-gray-700'
                    }`}
                  >
                    <div className={`p-2 rounded-full mr-3 ${
                      achievement.earned 
                        ? 'bg-yellow-100 dark:bg-yellow-800 text-yellow-700 dark:text-yellow-300' 
                        : 'bg-gray-200 dark:bg-gray-700 text-gray-500 dark:text-gray-400'
                    }`}>
                      <AchievementIcon className="h-5 w-5" />
                    </div>
                    <div>
                      <h4 className={`font-medium ${
                        achievement.earned 
                          ? 'text-yellow-800 dark:text-yellow-300' 
                          : 'text-gray-700 dark:text-gray-400'
                      }`}>
                        {achievement.title}
                      </h4>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {achievement.description}
                      </p>
                      {achievement.earned && achievement.date && (
                        <p className="text-xs text-gray-500 dark:text-gray-500 mt-1">
                          Earned on {new Date(achievement.date).toLocaleDateString()}
                        </p>
                      )}
                    </div>
                  </div>
                );
              })
              )}
            </div>
          </div>

          {/* Progress Charts Section */}
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow-md col-span-1 md:col-span-2 lg:col-span-3">
            <div className="flex items-center mb-4">
              <BarChart className="h-6 w-6 text-purple-600 dark:text-purple-400 mr-2" />
              <h3 className="font-bold text-gray-900 dark:text-gray-100">Progress Insights</h3>
            </div>

            {progressLoading ? (
              <p className="text-gray-700 dark:text-gray-200">Loading progress data...</p>
            ) : stats && stats.week && stats.week.daily_stats ? (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Weekly Study Time Chart */}
                <div className="bg-purple-50 dark:bg-purple-900/30 p-4 rounded-lg border border-purple-100 dark:border-purple-800">
                  <h4 className="text-lg font-medium text-purple-800 dark:text-purple-300 mb-2">Weekly Study Time</h4>
                  <div className="h-64">
                    <Bar 
                      aria-label="Weekly Study Time Bar Chart"
                      data={{
                        labels: stats.week.daily_stats.map(day => day.day_name),
                        datasets: [
                          {
                            label: 'Minutes Studied',
                            data: stats.week.daily_stats.map(day => day.minutes),
                            backgroundColor: darkMode 
                              ? 'rgba(147, 51, 234, 0.7)' // purple-600 with opacity for dark mode
                              : 'rgba(147, 51, 234, 0.5)', // purple-600 with opacity for light mode
                            borderColor: darkMode
                              ? 'rgba(167, 139, 250, 1)' // purple-400 for dark mode
                              : 'rgba(126, 34, 206, 1)', // purple-700 for light mode
                            borderWidth: 1,
                            borderRadius: 4,
                          }
                        ]
                      }}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                          y: {
                            beginAtZero: true,
                            ticks: {
                              color: darkMode ? '#e5e7eb' : '#4b5563', // gray-200 for dark, gray-600 for light
                            },
                            grid: {
                              color: darkMode ? 'rgba(75, 85, 99, 0.2)' : 'rgba(229, 231, 235, 0.5)', // Subtle grid lines
                            }
                          },
                          x: {
                            ticks: {
                              color: darkMode ? '#e5e7eb' : '#4b5563', // gray-200 for dark, gray-600 for light
                            },
                            grid: {
                              display: false
                            }
                          }
                        },
                        plugins: {
                          legend: {
                            display: false,
                          },
                          tooltip: {
                            backgroundColor: darkMode ? 'rgba(31, 41, 55, 0.9)' : 'rgba(255, 255, 255, 0.9)',
                            titleColor: darkMode ? '#e5e7eb' : '#111827',
                            bodyColor: darkMode ? '#e5e7eb' : '#111827',
                            borderColor: darkMode ? 'rgba(75, 85, 99, 0.2)' : 'rgba(229, 231, 235, 0.5)',
                            borderWidth: 1,
                            padding: 10,
                            displayColors: false,
                            callbacks: {
                              label: function(context) {
                                const minutes = context.raw;
                                const hours = Math.floor(minutes / 60);
                                const mins = minutes % 60;
                                return hours > 0 
                                  ? `${hours}h ${mins}m studied` 
                                  : `${mins}m studied`;
                              }
                            }
                          }
                        }
                      }}
                    />
                  </div>
                </div>

                {/* Study Stats Summary */}
                <div className="flex flex-col justify-between">
                  {/* Weekly Progress Insight */}
                  {stats.weekly_insight && (
                    <div className="bg-purple-50 dark:bg-purple-900/30 p-4 rounded-lg border border-purple-100 dark:border-purple-800 mb-4">
                      <h4 className="text-lg font-medium text-purple-800 dark:text-purple-300 mb-3">Weekly Insights</h4>

                      {/* Weekly Summary */}
                      {stats.weekly_insight.summary && (
                        <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm mb-4">
                          <div className="flex items-center mb-2">
                            <PieChart className="h-4 w-4 text-purple-500 mr-1" />
                            <p className="text-sm font-medium text-gray-700 dark:text-gray-300">Weekly Summary</p>
                          </div>
                          <p className="text-sm text-gray-600 dark:text-gray-400">
                            {stats.weekly_insight.summary}
                          </p>
                        </div>
                      )}

                      {/* Recommendations */}
                      {stats.weekly_insight.recommendations && stats.weekly_insight.recommendations.length > 0 && (
                        <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm mb-4">
                          <div className="flex items-center mb-2">
                            <TrendingUp className="h-4 w-4 text-blue-500 mr-1" />
                            <p className="text-sm font-medium text-gray-700 dark:text-gray-300">Recommendations</p>
                          </div>
                          <ul className="space-y-2">
                            {stats.weekly_insight.recommendations.map((recommendation, index) => (
                              <li key={index} className="flex items-start">
                                <span className="inline-flex items-center justify-center h-5 w-5 rounded-full bg-blue-100 dark:bg-blue-900 text-blue-600 dark:text-blue-300 text-xs mr-2 mt-0.5">
                                  {index + 1}
                                </span>
                                <p className="text-sm text-gray-600 dark:text-gray-400">{recommendation}</p>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}

                      <div className="grid grid-cols-2 gap-4 mb-4">
                        {/* Time Change */}
                        <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                          <div className="flex items-center justify-between">
                            <p className="text-sm text-gray-500 dark:text-gray-400">Study Time</p>
                            {stats.weekly_insight.time_change_pct > 0 ? (
                              <TrendingUp className="h-5 w-5 text-green-500" />
                            ) : stats.weekly_insight.time_change_pct < 0 ? (
                              <TrendingDown className="h-5 w-5 text-red-500" />
                            ) : (
                              <div className="h-5 w-5" />
                            )}
                          </div>
                          <p className={`text-xl font-bold ${
                            stats.weekly_insight.time_change_pct > 0 
                              ? 'text-green-600 dark:text-green-400' 
                              : stats.weekly_insight.time_change_pct < 0 
                                ? 'text-red-600 dark:text-red-400'
                                : 'text-gray-600 dark:text-gray-400'
                          }`}>
                            {stats.weekly_insight.time_change_pct > 0 ? '+' : ''}
                            {stats.weekly_insight.time_change_pct}%
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                            vs previous week
                          </p>
                        </div>

                        {/* Sessions Change */}
                        <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                          <div className="flex items-center justify-between">
                            <p className="text-sm text-gray-500 dark:text-gray-400">Sessions</p>
                            {stats.weekly_insight.sessions_change_pct > 0 ? (
                              <TrendingUp className="h-5 w-5 text-green-500" />
                            ) : stats.weekly_insight.sessions_change_pct < 0 ? (
                              <TrendingDown className="h-5 w-5 text-red-500" />
                            ) : (
                              <div className="h-5 w-5" />
                            )}
                          </div>
                          <p className={`text-xl font-bold ${
                            stats.weekly_insight.sessions_change_pct > 0 
                              ? 'text-green-600 dark:text-green-400' 
                              : stats.weekly_insight.sessions_change_pct < 0 
                                ? 'text-red-600 dark:text-red-400'
                                : 'text-gray-600 dark:text-gray-400'
                          }`}>
                            {stats.weekly_insight.sessions_change_pct > 0 ? '+' : ''}
                            {stats.weekly_insight.sessions_change_pct}%
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                            vs previous week
                          </p>
                        </div>
                      </div>

                      <div className="grid grid-cols-2 gap-4">
                        {/* Most Productive Day */}
                        {stats.week.most_productive_day && stats.week.most_productive_day.minutes > 0 && (
                          <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                            <div className="flex items-center">
                              <Star className="h-4 w-4 text-yellow-500 mr-1" />
                              <p className="text-sm text-gray-500 dark:text-gray-400">Most Productive</p>
                            </div>
                            <p className="text-lg font-bold text-purple-600 dark:text-purple-400 mt-1">
                              {stats.week.most_productive_day.day_name}
                            </p>
                            <p className="text-xs text-gray-500 dark:text-gray-400">
                              {Math.floor(stats.week.most_productive_day.minutes / 60)}h {stats.week.most_productive_day.minutes % 60}m
                            </p>
                          </div>
                        )}

                        {/* Current Streak */}
                        <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                          <div className="flex items-center">
                            <Flame className="h-4 w-4 text-orange-500 mr-1" />
                            <p className="text-sm text-gray-500 dark:text-gray-400">Current Streak</p>
                          </div>
                          <p className="text-lg font-bold text-purple-600 dark:text-purple-400 mt-1">
                            {stats.week.streak} {stats.week.streak === 1 ? 'day' : 'days'}
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400">
                            Keep it going!
                          </p>
                        </div>
                      </div>
                    </div>
                  )}
                  {/* Today's Stats */}
                  <div className="bg-purple-50 dark:bg-purple-900/30 p-4 rounded-lg border border-purple-100 dark:border-purple-800 mb-4">
                    <h4 className="text-lg font-medium text-purple-800 dark:text-purple-300 mb-2">Today's Progress</h4>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                        <p className="text-sm text-gray-500 dark:text-gray-400">Study Sessions</p>
                        <p className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                          {stats.today.sessions_count || 0}
                        </p>
                      </div>
                      <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                        <p className="text-sm text-gray-500 dark:text-gray-400">Time Studied</p>
                        <p className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                          {stats.today.minutes 
                            ? `${Math.floor(stats.today.minutes / 60)}h ${stats.today.minutes % 60}m`
                            : '0m'}
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* Weekly Stats */}
                  <div className="bg-purple-50 dark:bg-purple-900/30 p-4 rounded-lg border border-purple-100 dark:border-purple-800">
                    <h4 className="text-lg font-medium text-purple-800 dark:text-purple-300 mb-2">Weekly Summary</h4>
                    <div className="grid grid-cols-2 gap-4">
                      <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                        <p className="text-sm text-gray-500 dark:text-gray-400">Total Sessions</p>
                        <p className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                          {stats.week.sessions_count || 0}
                        </p>
                      </div>
                      <div className="bg-white dark:bg-gray-800 p-3 rounded-lg shadow-sm">
                        <p className="text-sm text-gray-500 dark:text-gray-400">Total Time</p>
                        <p className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                          {stats.week.minutes 
                            ? `${Math.floor(stats.week.minutes / 60)}h ${stats.week.minutes % 60}m`
                            : '0m'}
                        </p>
                      </div>
                    </div>
                    <div className="mt-4">
                      <Link 
                        to="/progress" 
                        className="inline-flex items-center text-sm text-purple-600 dark:text-purple-400 hover:text-purple-800 dark:hover:text-purple-300"
                      >
                        View detailed progress <svg className="ml-1 h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" /></svg>
                      </Link>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <span role="img" aria-label="No data" className="text-6xl mb-4">📉</span>
                <p className="text-gray-700 dark:text-gray-300 mb-4">No progress data available yet.</p>
                <Link 
                  to="/progress" 
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500"
                >
                  Start Tracking Progress
                </Link>
              </div>
            )}
          </div>

          {/* Security & Compliance Section */}
          <div className="bg-white dark:bg-gray-800 p-8 rounded-lg shadow-md col-span-1 md:col-span-2 lg:col-span-3 border border-green-100 dark:border-green-900">
            <div className="flex items-center mb-4">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-7 w-7 text-green-600 dark:text-green-400 mr-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
              <h3 className="text-xl font-semibold text-green-700 dark:text-green-300">Your Data is Safe with Us</h3>
            </div>

            <div className="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg mb-4">
              <p className="text-base text-green-700 dark:text-green-300 leading-relaxed">
                We prioritize your privacy and data security. Your information is protected with advanced encryption and handled according to the highest compliance standards.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
              <div className="bg-green-50 dark:bg-green-900/30 p-4 rounded-lg border border-green-100 dark:border-green-800">
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center h-8 w-8 rounded-full bg-green-100 dark:bg-green-800 mr-2">
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-green-700 dark:text-green-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 6l3 1m0 0l-3 9a5.002 5.002 0 006.001 0M6 7l3 9M6 7l6-2m6 2l3-1m-3 1l-3 9a5.002 5.002 0 006.001 0M18 7l3 9m-3-9l-6-2m0-2v2m0 16V5m0 16H9m3 0h3" />
                    </svg>
                  </span>
                  <span className="font-medium text-green-700 dark:text-green-300">GDPR Compliant</span>
                </div>
                <p className="text-sm text-green-600 dark:text-green-400 pl-10">
                  You have full control over your personal data with rights to access, modify, or delete it at any time.
                </p>
              </div>

              <div className="bg-blue-50 dark:bg-blue-900/30 p-4 rounded-lg border border-blue-100 dark:border-blue-800">
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center h-8 w-8 rounded-full bg-blue-100 dark:bg-blue-800 mr-2">
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-blue-700 dark:text-blue-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                    </svg>
                  </span>
                  <span className="font-medium text-blue-700 dark:text-blue-300">FERPA Compliant</span>
                </div>
                <p className="text-sm text-blue-600 dark:text-blue-400 pl-10">
                  Your educational records are protected according to federal privacy laws for students.
                </p>
              </div>

              <div className="bg-purple-50 dark:bg-purple-900/30 p-4 rounded-lg border border-purple-100 dark:border-purple-800">
                <div className="flex items-center mb-2">
                  <span className="inline-flex items-center justify-center h-8 w-8 rounded-full bg-purple-100 dark:bg-purple-800 mr-2">
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-purple-700 dark:text-purple-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                  </span>
                  <span className="font-medium text-purple-700 dark:text-purple-300">AES-256 Encryption</span>
                </div>
                <p className="text-sm text-purple-600 dark:text-purple-400 pl-10">
                  Your data is secured with military-grade encryption technology, keeping it safe and private.
                </p>
              </div>
            </div>

            <div className="flex items-center justify-center space-x-6 mt-2">
              <Link to="/privacy-policy" className="flex items-center text-sm text-green-600 dark:text-green-400 hover:text-green-800 dark:hover:text-green-200 transition-colors">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Privacy Policy
              </Link>
              <Link to="/terms" className="flex items-center text-sm text-green-600 dark:text-green-400 hover:text-green-800 dark:hover:text-green-200 transition-colors">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z" />
                </svg>
                Terms of Service
              </Link>
            </div>
          </div>
        </div>
        </div>
      </div>
    </div>
  );
}

export default UserDashboard;
