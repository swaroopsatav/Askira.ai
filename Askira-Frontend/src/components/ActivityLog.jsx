import React, { useState, useEffect } from 'react';
import activityLogService from '../services/activityLogService';
import { useAuth } from '../contexts/AuthContext';
import LoadingIndicator from './LoadingIndicator';

/**
 * Component for displaying user activity logs
 */
const ActivityLog = ({ limit = 10, showTitle = true }) => {
  const { currentUser } = useAuth();
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchActivities = async () => {
      setLoading(true);
      try {
        const response = await activityLogService.getMyActivities();
        if (response && response.data) {
          // Sort activities by timestamp (newest first) and limit the number
          const sortedActivities = response.data
            .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
            .slice(0, limit);
          setActivities(sortedActivities);
        }
      } catch (err) {
        console.error('Error fetching activity logs:', err);
        setError('Failed to load activity logs. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    if (currentUser) {
      fetchActivities();
    }
  }, [currentUser, limit]);

  // Format timestamp to a readable date
  const formatDate = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  // Get activity type display name
  const getActivityTypeDisplay = (type) => {
    const activityTypes = {
      login: 'Login',
      logout: 'Logout',
      register: 'Registration',
      password_reset: 'Password Reset',
      profile_update: 'Profile Update',
      profile_delete: 'Profile Deletion',
      study_session_create: 'Study Session Created',
      study_challenge_create: 'Study Challenge Created',
      study_challenge_update: 'Study Challenge Updated',
      report_create: 'Report Created',
      report_generate: 'Report Generated',
      report_email: 'Report Emailed',
      report_delete: 'Report Deleted',
      chat_session_create: 'Chat Session Created',
      chat_message_send: 'Chat Message Sent'
    };
    
    return activityTypes[type] || type;
  };

  // Get icon for activity type
  const getActivityIcon = (type) => {
    // This could be expanded to include actual icons
    return '📝';
  };

  if (loading) {
    return <LoadingIndicator />;
  }

  if (error) {
    return <div className="text-red-500">{error}</div>;
  }

  if (activities.length === 0) {
    return <div className="text-gray-500">No activity logs found.</div>;
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-4">
      {showTitle && <h2 className="text-xl font-semibold mb-4">Activity Log</h2>}
      
      <div className="space-y-2">
        {activities.map((activity) => (
          <div 
            key={activity.id} 
            className="border-b border-gray-200 pb-2 last:border-b-0"
          >
            <div className="flex items-start">
              <div className="mr-2">{getActivityIcon(activity.activity_type)}</div>
              <div className="flex-1">
                <div className="font-medium">
                  {getActivityTypeDisplay(activity.activity_type)}
                </div>
                <div className="text-sm text-gray-600">{activity.description}</div>
                <div className="text-xs text-gray-500 mt-1">
                  {formatDate(activity.timestamp)}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ActivityLog;