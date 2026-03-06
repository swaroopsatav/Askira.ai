import React, {useState, useEffect} from 'react';
import {Link, useNavigate} from 'react-router-dom';
import {useAuth} from '../contexts/AuthContext';
import {useNotification} from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import {
    CheckCircle, XCircle, AlertTriangle, Eye,
    UserX, UserCheck, Clock, Calendar
} from 'lucide-react';

function ForumModerationPage() {
    const navigate = useNavigate();
    const {currentUser} = useAuth();
    const {showNotification} = useNotification();

    const [activeTab, setActiveTab] = useState('reports');
    const [reports, setReports] = useState([]);
    const [bans, setBans] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    // Ban form state
    const [showBanForm, setShowBanForm] = useState(false);
    const [banUserId, setBanUserId] = useState('');
    const [banReason, setBanReason] = useState('');
    const [banEndDate, setBanEndDate] = useState('');
    const [submittingBan, setSubmittingBan] = useState(false);

    // Report detail state
    const [showReportDetail, setShowReportDetail] = useState(false);
    const [selectedReport, setSelectedReport] = useState(null);
    const [reportStatus, setReportStatus] = useState('');
    const [submittingReport, setSubmittingReport] = useState(false);

    // Check if user is admin
    useEffect(() => {
        if (currentUser && currentUser.role !== 'admin') {
            showNotification('You do not have permission to access this page', 'error');
            navigate('/forum');
        }
    }, [currentUser, navigate, showNotification]);

    // Fetch reports and bans
    useEffect(() => {
        const fetchData = async () => {
            if (!currentUser || currentUser.role !== 'admin') return;

            setLoading(true);
            try {
                if (activeTab === 'reports') {
                    const response = await forumAPI.getAllReports();
                    // Ensure reports is an array
                    setReports(Array.isArray(response.data) ? response.data : response.data.results || []);
                } else {
                    const response = await forumAPI.getUserBans();
                    // Ensure bans is an array
                    setBans(Array.isArray(response.data) ? response.data : response.data.results || []);
                }
                setLoading(false);
            } catch (err) {
                setError(`Failed to load ${activeTab}`);
                setLoading(false);
                console.error(err);
            }
        };

        fetchData();
    }, [activeTab, currentUser]);

    const handleTabChange = (tab) => {
        setActiveTab(tab);
    };

    const handleViewReport = (report) => {
        setSelectedReport(report);
        setReportStatus(report.status);
        setShowReportDetail(true);
    };

    const handleUpdateReportStatus = async (e) => {
        e.preventDefault();

        setSubmittingReport(true);
        try {
            await forumAPI.updateReport(selectedReport.id, {status: reportStatus});

            // Update the report in the list
            const updatedReports = reports.map(report =>
                report.id === selectedReport.id ? {...report, status: reportStatus} : report
            );
            setReports(updatedReports);

            setShowReportDetail(false);
            showNotification('Report status updated successfully', 'success');
        } catch (err) {
            showNotification('Failed to update report status', 'error');
            console.error(err);
        } finally {
            setSubmittingReport(false);
        }
    };

    const handleBanUser = async (e) => {
        e.preventDefault();

        if (!banUserId || !banReason) {
            showNotification('Please fill in all required fields', 'error');
            return;
        }

        setSubmittingBan(true);
        try {
            const banData = {
                user: banUserId,
                reason: banReason,
                end_date: banEndDate || null // If no end date, it's a permanent ban
            };

            await forumAPI.banUser(banData);

            // Refresh bans list
            const response = await forumAPI.getUserBans();
            // Ensure bans is an array
            setBans(Array.isArray(response.data) ? response.data : response.data.results || []);

            // Reset form
            setBanUserId('');
            setBanReason('');
            setBanEndDate('');
            setShowBanForm(false);

            showNotification('User banned successfully', 'success');
        } catch (err) {
            showNotification('Failed to ban user', 'error');
            console.error(err);
        } finally {
            setSubmittingBan(false);
        }
    };

    const handleToggleBanStatus = async (banId, currentStatus) => {
        try {
            if (currentStatus) {
                await forumAPI.deactivateBan(banId);
            } else {
                await forumAPI.activateBan(banId);
            }

            // Refresh bans list
            const response = await forumAPI.getUserBans();
            // Ensure bans is an array
            setBans(Array.isArray(response.data) ? response.data : response.data.results || []);

            showNotification(`Ban ${currentStatus ? 'deactivated' : 'activated'} successfully`, 'success');
        } catch (err) {
            showNotification('Failed to update ban status', 'error');
            console.error(err);
        }
    };

    // Redirect if user is not logged in
    useEffect(() => {
        if (!currentUser) {
            navigate('/login', {state: {from: '/forum/moderation'}});
        }
    }, [currentUser, navigate]);

    if (loading) {
        return (
            <div className="flex justify-center items-center h-screen">
                <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
            </div>
        );
    }

    return (
        <div className="container mx-auto py-8 px-4">
            <div className="mb-4">
                <Link to="/forum" className="text-indigo-600 hover:text-indigo-800">
                    &larr; Back to Forum
                </Link>
            </div>

            <h1 className="text-3xl font-bold text-gray-900 mb-6">Forum Moderation</h1>

            {/* Tabs */}
            <div className="flex justify-between items-center mb-6">
                <div className="border-b border-gray-200">
                    <nav className="-mb-px flex">
                        <button
                            onClick={() => handleTabChange('reports')}
                            className={`py-4 px-6 text-center border-b-2 font-medium text-sm ${
                                activeTab === 'reports'
                                    ? 'border-indigo-500 text-indigo-600'
                                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                            }`}
                        >
                            Reports
                        </button>
                        <button
                            onClick={() => handleTabChange('bans')}
                            className={`py-4 px-6 text-center border-b-2 font-medium text-sm ${
                                activeTab === 'bans'
                                    ? 'border-indigo-500 text-indigo-600'
                                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                            }`}
                        >
                            User Bans
                        </button>
                    </nav>
                </div>
                <Link
                    to="/forum/analytics"
                    className="px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                    View Analytics
                </Link>
            </div>

            {error && (
                <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
                    {error}
                </div>
            )}

            {/* Reports Tab */}
            {activeTab === 'reports' && (
                <div>
                    <div className="flex justify-between items-center mb-4">
                        <h2 className="text-xl font-semibold text-gray-800">Content Reports</h2>
                    </div>

                    {!Array.isArray(reports) || reports.length === 0 ? (
                        <div className="bg-gray-100 p-6 rounded-lg text-center">
                            <p className="text-gray-600">No reports found.</p>
                        </div>
                    ) : (
                        <div className="bg-white shadow overflow-hidden sm:rounded-md">
                            <ul className="divide-y divide-gray-200">
                                {reports.map(report => (
                                    <li key={report.id}>
                                        <div className="px-4 py-4 sm:px-6">
                                            <div className="flex items-center justify-between">
                                                <div>
                                                    <p className="text-sm font-medium text-indigo-600 truncate">
                                                        {report.content_type === 'thread' ? 'Thread Report' : 'Reply Report'}
                                                    </p>
                                                    <p className="mt-1 text-sm text-gray-500">
                                                        Reason: {report.reason}
                                                    </p>
                                                </div>
                                                <div className="flex items-center">
                          <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                              report.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                                  report.status === 'reviewed' ? 'bg-blue-100 text-blue-800' :
                                      report.status === 'resolved' ? 'bg-green-100 text-green-800' :
                                          'bg-red-100 text-red-800'
                          }`}>
                            {report.status}
                          </span>
                                                    <button
                                                        onClick={() => handleViewReport(report)}
                                                        className="ml-4 text-indigo-600 hover:text-indigo-900"
                                                    >
                                                        <Eye size={18}/>
                                                    </button>
                                                </div>
                                            </div>
                                            <div className="mt-2 sm:flex sm:justify-between">
                                                <div className="sm:flex">
                                                    <p className="flex items-center text-sm text-gray-500">
                                                        Reported
                                                        by: {report.reporter.username || report.reporter.nickname}
                                                    </p>
                                                </div>
                                                <div className="mt-2 flex items-center text-sm text-gray-500 sm:mt-0">
                                                    <p>
                                                        {new Date(report.created_at).toLocaleString()}
                                                    </p>
                                                </div>
                                            </div>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}

            {/* Bans Tab */}
            {activeTab === 'bans' && (
                <div>
                    <div className="flex justify-between items-center mb-4">
                        <h2 className="text-xl font-semibold text-gray-800">User Bans</h2>
                        <button
                            onClick={() => setShowBanForm(true)}
                            className="px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                        >
                            Ban User
                        </button>
                    </div>

                    {!Array.isArray(bans) || bans.length === 0 ? (
                        <div className="bg-gray-100 p-6 rounded-lg text-center">
                            <p className="text-gray-600">No banned users found.</p>
                        </div>
                    ) : (
                        <div className="bg-white shadow overflow-hidden sm:rounded-md">
                            <ul className="divide-y divide-gray-200">
                                {bans.map(ban => (
                                    <li key={ban.id}>
                                        <div className="px-4 py-4 sm:px-6">
                                            <div className="flex items-center justify-between">
                                                <div>
                                                    <p className="text-sm font-medium text-indigo-600 truncate">
                                                        {ban.user.username || ban.user.nickname}
                                                    </p>
                                                    <p className="mt-1 text-sm text-gray-500">
                                                        Reason: {ban.reason}
                                                    </p>
                                                </div>
                                                <div className="flex items-center">
                          <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                              ban.is_active ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-800'
                          }`}>
                            {ban.is_active ? 'Active' : 'Inactive'}
                          </span>
                                                    <button
                                                        onClick={() => handleToggleBanStatus(ban.id, ban.is_active)}
                                                        className={`ml-4 ${
                                                            ban.is_active ? 'text-green-600 hover:text-green-900' : 'text-red-600 hover:text-red-900'
                                                        }`}
                                                        title={ban.is_active ? 'Deactivate Ban' : 'Activate Ban'}
                                                    >
                                                        {ban.is_active ? <UserCheck size={18}/> : <UserX size={18}/>}
                                                    </button>
                                                </div>
                                            </div>
                                            <div className="mt-2 sm:flex sm:justify-between">
                                                <div className="sm:flex">
                                                    <p className="flex items-center text-sm text-gray-500">
                                                        Banned by: {ban.banned_by.username || ban.banned_by.nickname}
                                                    </p>
                                                </div>
                                                <div className="mt-2 flex items-center text-sm text-gray-500 sm:mt-0">
                                                    <div className="flex items-center">
                                                        <Clock size={16} className="mr-1"/>
                                                        <span>Start: {new Date(ban.start_date).toLocaleDateString()}</span>
                                                    </div>
                                                    {ban.end_date && (
                                                        <div className="flex items-center ml-4">
                                                            <Calendar size={16} className="mr-1"/>
                                                            <span>End: {new Date(ban.end_date).toLocaleDateString()}</span>
                                                        </div>
                                                    )}
                                                    {!ban.end_date && (
                                                        <div className="flex items-center ml-4">
                                                            <AlertTriangle size={16} className="mr-1"/>
                                                            <span>Permanent</span>
                                                        </div>
                                                    )}
                                                </div>
                                            </div>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                </div>
            )}

            {/* Ban User Modal */}
            {showBanForm && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 max-w-md w-full">
                        <h3 className="text-lg font-semibold mb-4">Ban User</h3>
                        <form onSubmit={handleBanUser}>
                            <div className="mb-4">
                                <label className="block text-gray-700 mb-2">User ID</label>
                                <input
                                    type="text"
                                    value={banUserId}
                                    onChange={(e) => setBanUserId(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    placeholder="Enter user ID"
                                    required
                                />
                            </div>
                            <div className="mb-4">
                                <label className="block text-gray-700 mb-2">Reason</label>
                                <textarea
                                    value={banReason}
                                    onChange={(e) => setBanReason(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                    rows="3"
                                    placeholder="Enter reason for ban"
                                    required
                                ></textarea>
                            </div>
                            <div className="mb-4">
                                <label className="block text-gray-700 mb-2">End Date (leave empty for permanent
                                    ban)</label>
                                <input
                                    type="date"
                                    value={banEndDate}
                                    onChange={(e) => setBanEndDate(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                />
                            </div>
                            <div className="flex justify-end space-x-2">
                                <button
                                    type="button"
                                    onClick={() => setShowBanForm(false)}
                                    className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                                >
                                    Cancel
                                </button>
                                <button
                                    type="submit"
                                    disabled={submittingBan}
                                    className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:opacity-50"
                                >
                                    {submittingBan ? 'Banning...' : 'Ban User'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Report Detail Modal */}
            {showReportDetail && selectedReport && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-lg p-6 max-w-lg w-full">
                        <h3 className="text-lg font-semibold mb-4">Report Details</h3>
                        <div className="mb-4">
                            <p className="text-sm text-gray-500 mb-1">Type: {selectedReport.content_type === 'thread' ? 'Thread' : 'Reply'}</p>
                            <p className="text-sm text-gray-500 mb-1">Reason: {selectedReport.reason}</p>
                            <p className="text-sm text-gray-500 mb-1">Reported
                                by: {selectedReport.reporter.username || selectedReport.reporter.nickname}</p>
                            <p className="text-sm text-gray-500 mb-1">Date: {new Date(selectedReport.created_at).toLocaleString()}</p>
                            <p className="text-sm text-gray-500 mb-3">Status: {selectedReport.status}</p>

                            <div className="bg-gray-100 p-3 rounded mb-3">
                                <p className="text-sm font-medium text-gray-700 mb-1">Details:</p>
                                <p className="text-sm text-gray-600">{selectedReport.details || 'No additional details provided.'}</p>
                            </div>

                            <div className="bg-gray-100 p-3 rounded">
                                <p className="text-sm font-medium text-gray-700 mb-1">Reported Content:</p>
                                <Link
                                    to={`/forum/thread/${selectedReport.thread ? selectedReport.thread.id : selectedReport.reply.thread}`}
                                    className="text-sm text-indigo-600 hover:text-indigo-800"
                                >
                                    View in Thread
                                </Link>
                            </div>
                        </div>

                        <form onSubmit={handleUpdateReportStatus}>
                            <div className="mb-4">
                                <label className="block text-gray-700 mb-2">Update Status</label>
                                <select
                                    value={reportStatus}
                                    onChange={(e) => setReportStatus(e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                >
                                    <option value="pending">Pending Review</option>
                                    <option value="reviewed">Reviewed</option>
                                    <option value="resolved">Resolved</option>
                                    <option value="dismissed">Dismissed</option>
                                </select>
                            </div>
                            <div className="flex justify-end space-x-2">
                                <button
                                    type="button"
                                    onClick={() => setShowReportDetail(false)}
                                    className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                                >
                                    Close
                                </button>
                                <button
                                    type="submit"
                                    disabled={submittingReport || reportStatus === selectedReport.status}
                                    className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
                                >
                                    {submittingReport ? 'Updating...' : 'Update Status'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
}

export default ForumModerationPage;