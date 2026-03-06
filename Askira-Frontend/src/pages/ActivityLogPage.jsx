import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import ActivityLog from '../components/ActivityLog';

/**
 * Page for displaying user activity logs
 */
const ActivityLogPage = () => {
  const { currentUser } = useAuth();
  const [limit, setLimit] = useState(20);

  // Options for the number of logs to display
  const limitOptions = [10, 20, 50, 100];

  return (
    <div className="container mx-auto py-8 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold">Activity Log</h1>
          
          <div className="flex items-center">
            <label htmlFor="limit" className="mr-2 text-sm text-gray-600">
              Show:
            </label>
            <select
              id="limit"
              value={limit}
              onChange={(e) => setLimit(Number(e.target.value))}
              className="border border-gray-300 rounded px-2 py-1 text-sm"
            >
              {limitOptions.map(option => (
                <option key={option} value={option}>{option} entries</option>
              ))}
            </select>
          </div>
        </div>

        {currentUser ? (
          <ActivityLog limit={limit} showTitle={false} />
        ) : (
          <div className="bg-yellow-100 border-l-4 border-yellow-500 text-yellow-700 p-4 mb-4">
            <p>Please log in to view your activity log.</p>
          </div>
        )}

        <div className="mt-8 bg-gray-50 p-4 rounded-lg border border-gray-200">
          <h2 className="text-lg font-semibold mb-2">About Activity Logging</h2>
          <p className="text-gray-700 mb-4">
            Askira keeps track of your activities to help you monitor your account usage and security.
            We log actions such as logins, profile updates, and study-related activities.
          </p>
          <p className="text-gray-700">
            This information is only visible to you and is used to enhance your experience and security.
          </p>
        </div>
      </div>
    </div>
  );
};

export default ActivityLogPage;