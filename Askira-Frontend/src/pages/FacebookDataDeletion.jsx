import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { authAPI } from '../utils/api';
import Button from '../components/Button';

function FacebookDataDeletion() {
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState('');
  const { currentUser } = useAuth();

  const handleDeleteData = async () => {
    setLoading(true);
    setError('');
    setSuccess(false);

    try {
      // Call the API endpoint to request Facebook Page data deletion
      await authAPI.deleteFacebookPageData();
      setSuccess(true);
    } catch (error) {
      let errorMessage = 'An error occurred while processing your request. Please try again later.';
      if (error.customMessage) {
        errorMessage = error.customMessage;
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      console.error('Error deleting Facebook Page data:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto py-8 px-4 max-w-2xl">
      <h1 className="text-3xl font-bold mb-6">Facebook Data Deletion</h1>

      <div className="bg-white p-6 rounded shadow-md">
        <p className="mb-4">
          This page allows you to request deletion of your data associated with our Facebook Page integration.
          This is in compliance with Facebook's Platform Policy requirements.
        </p>

        <p className="mb-4">
          When you request data deletion, we will remove all data associated with your Facebook account from our systems.
          This includes any information we've collected through our Facebook Page integration, such as:
        </p>

        <ul className="list-disc pl-8 mb-4">
          <li>Your Facebook profile information</li>
          <li>Any permissions you've granted to our app</li>
          <li>Activity data related to your Facebook account</li>
          <li>Any content you've shared with our app through Facebook</li>
        </ul>

        <p className="mb-6">
          Please note that this action cannot be undone. If you wish to use our Facebook integration features in the future,
          you will need to reconnect your Facebook account.
        </p>

        <p className="mb-6 text-sm text-gray-600">
          <strong>Note:</strong> This data deletion mechanism is provided in accordance with Facebook's Platform Policy.
          For more information about how Facebook handles your data, please visit our 
          <a href="/facebook-privacy-policy.html" target="_blank" rel="noopener noreferrer" className="text-blue-500 hover:underline ml-1">
            Facebook Privacy Policy
          </a> page.
        </p>

        {success ? (
          <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-4">
            <p>Your request has been submitted successfully. We will process your data deletion request as soon as possible.</p>
          </div>
        ) : (
          <Button
            onClick={handleDeleteData}
            loading={loading}
            className="w-full"
          >
            Request Data Deletion
          </Button>
        )}

        {error && <p className="mt-4 text-red-500">{error}</p>}
      </div>
    </div>
  );
}

export default FacebookDataDeletion;
