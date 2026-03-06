import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import { authAPI } from '../utils/api';
import { useNavigate, Link } from 'react-router-dom';
import { CircularProgressbar, buildStyles } from 'react-circular-progressbar';
import 'react-circular-progressbar/dist/styles.css';
import activityLogService from '../services/activityLogService';
import { FaFacebook } from 'react-icons/fa';

function Profile() {
  const { currentUser, logout, disconnectFacebook, getSocialAccounts } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [fetchLoading, setFetchLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    firstname: '',
    lastname: '',
    bio: '',
    nickname: ''
  });
  const [formErrors, setFormErrors] = useState({});

  // Social accounts state
  const [socialAccounts, setSocialAccounts] = useState([]);
  const [loadingSocial, setLoadingSocial] = useState(true);
  const [socialMessage, setSocialMessage] = useState('');
  const [disconnectLoading, setDisconnectLoading] = useState(false);

  // Profile completeness state
  const [profileCompleteness, setProfileCompleteness] = useState({
    is_complete: false,
    completeness_percentage: 0,
    incomplete_fields: []
  });
  const [checkingProfile, setCheckingProfile] = useState(true);

  // Study progress state
  const [progressStats, setProgressStats] = useState(null);
  const [loadingProgress, setLoadingProgress] = useState(true);

  // Fetch user profile data when component mounts
  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await authAPI.getProfile();
       // console.log(response.data);
        //if (response.data.success) {
          const userData = response.data;
          //console.log(userData);
          setFormData({
            email: userData.email || '',
            username: userData.username || '',
            firstname: userData.firstname || '',
            lastname: userData.lastname || '',
            bio: userData.bio || '',
            nickname: userData.nickname || ''
          });
       // }
      } catch (error) {
        setMessage('Error fetching profile data. Please refresh the page.');
      } finally {
        setFetchLoading(false);
      }
    };

    fetchProfile();
  }, []);

  // Fetch profile completeness status
  useEffect(() => {
    const checkProfileCompleteness = async () => {
      setCheckingProfile(true);
      try {
        const response = await authAPI.checkProfile();
       console.log(response.data);
        if (response.data.status === 'success') {
          setProfileCompleteness(response.data);
        }
      } catch (error) {
        console.error('Error checking profile completeness:', error);
      } finally {
        setCheckingProfile(false);
      }
    };

    checkProfileCompleteness();
  }, [formData]); // Re-check when form data changes

  // Fetch study progress data
  useEffect(() => {
    const fetchProgressStats = async () => {
      setLoadingProgress(true);
      try {
        const response = await authAPI.fetchprofilestats();
      //  console.log(response.data);
        if (response.data.success) {
          setProgressStats(response.data);
        }
      } catch (error) {
        console.error('Error fetching progress stats:', error);
      } finally {
        setLoadingProgress(false);
      }
    };

    fetchProgressStats();
  }, []);

  // Fetch social accounts
  useEffect(() => {
    const fetchSocialAccounts = async () => {
      setLoadingSocial(true);
      setSocialMessage('');
      try {
        const response = await getSocialAccounts();
        if (response.data && response.data.social_accounts) {
          setSocialAccounts(response.data.social_accounts);
        }
      } catch (error) {
        console.error('Error fetching social accounts:', error);
        setSocialMessage('Failed to load connected social accounts');
      } finally {
        setLoadingSocial(false);
      }
    };

    fetchSocialAccounts();
  }, [getSocialAccounts]);

  // Handle Facebook disconnect
  const handleDisconnectFacebook = async () => {
    if (!window.confirm('Are you sure you want to disconnect your Facebook account? This will delete your Facebook connection data.')) {
      return;
    }

    setDisconnectLoading(true);
    setSocialMessage('');
    try {
      await disconnectFacebook();

      // Update the social accounts list
      setSocialAccounts(prevAccounts => 
        prevAccounts.filter(account => account.provider !== 'facebook')
      );

      setSocialMessage('Facebook account successfully disconnected');
    } catch (error) {
      console.error('Error disconnecting Facebook account:', error);
      setSocialMessage('Failed to disconnect Facebook account');
    } finally {
      setDisconnectLoading(false);
    }
  };

  // Function to check if a field is incomplete
  const isFieldIncomplete = (fieldName) => {
    return profileCompleteness.incomplete_fields.includes(fieldName);
  };

  // Function to refresh profile completeness check
  const refreshProfileCheck = async () => {
    setCheckingProfile(true);
    try {
      const response = await authAPI.checkProfile();
      if (response.data.success) {
        setProfileCompleteness(response.data.data);
      }
    } catch (error) {
      console.error('Error checking profile completeness:', error);
    } finally {
      setCheckingProfile(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });

    // Clear error for this field when user types
    if (formErrors[name]) {
      setFormErrors({ ...formErrors, [name]: '' });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');

    try {
      const response = await authAPI.updateProfile(formData);
      console.log(response.data.data);
      if (response.data.success) {
        setMessage('Profile updated successfully!');

        // Log profile update activity
        activityLogService.logActivity(
          'profile_update',
          'User profile updated successfully',
          { 
            username: formData.username,
            email: formData.email,
            fields_updated: Object.keys(formData).filter(key => formData[key])
          }
        );

        // Refresh profile completeness status after successful update
        await refreshProfileCheck();
      } else {
        setMessage(response.data.message || 'Error updating profile. Please try again.');
      }
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Error updating profile. Please try again.';
      setMessage(errorMessage);

      // Set form errors if they're returned from the API
      if (error.response?.data?.errors) {
        setFormErrors(error.response.data.errors);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteClick = () => {
    setShowDeleteConfirm(true);
  };

  const handleCancelDelete = () => {
    setShowDeleteConfirm(false);
  };

  const handleConfirmDelete = async () => {
    setDeleteLoading(true);
    try {
      // Store username before deletion for activity logging
      const username = currentUser?.username;
      const email = formData.email;

      const response = await authAPI.deleteProfile();
      if (response.data.success) {
        // Log profile deletion activity
        activityLogService.logActivity(
          'profile_delete',
          'User profile deleted successfully',
          { username, email }
        );

        // Log the user out and redirect to login page
        await logout();
        navigate('/login');
      } else {
        setMessage(response.data.message || 'Error deleting profile. Please try again.');
        setShowDeleteConfirm(false);
      }
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Error deleting profile. Please try again.';
      setMessage(errorMessage);
      setShowDeleteConfirm(false);
    } finally {
      setDeleteLoading(false);
    }
  };

  return (
    <div className="container mx-auto py-8 px-4 max-w-md">
      <h2 className="text-2xl font-bold mb-6">Your Profile</h2>

      {/* Profile Completeness Section */}
      {!fetchLoading && !checkingProfile && (
        <div className="bg-white p-6 rounded shadow-md mb-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">Profile Completeness</h3>
            <button 
              onClick={refreshProfileCheck}
              className="text-blue-500 hover:text-blue-700 text-sm"
              disabled={checkingProfile}
            >
              Refresh
            </button>
          </div>

          <div className="flex items-center space-x-6">
            <div className="w-24 h-24">
              <CircularProgressbar 
                value={profileCompleteness.completeness_percentage} 
                text={`${Math.round(profileCompleteness.completeness_percentage)}%`}
                styles={buildStyles({
                  textSize: '16px',
                  pathColor: profileCompleteness.is_complete ? '#10B981' : '#3B82F6',
                  textColor: '#1F2937',
                  trailColor: '#E5E7EB',
                })}
              />
            </div>

            <div className="flex-1">
              {profileCompleteness.is_complete ? (
                <p className="text-green-600 font-medium">Your profile is complete! 🎉</p>
              ) : (
                <>
                  <p className="text-gray-700 mb-2">
                    Complete your profile to get the most out of Askira.
                  </p>
                  {profileCompleteness.incomplete_fields.length > 0 && (
                    <div className="text-sm text-gray-600">
                      <p className="font-medium mb-1">Missing information:</p>
                      <ul className="list-disc list-inside">
                        {profileCompleteness.incomplete_fields.map(field => (
                          <li key={field}>{field.replace('_', ' ')}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Study Progress Section */}
      {!fetchLoading && !loadingProgress && (
        <div className="bg-white p-6 rounded shadow-md mb-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">Study Progress</h3>
            <Link 
              to="/progress"
              className="text-blue-500 hover:text-blue-700 text-sm"
            >
              View Full Dashboard
            </Link>
          </div>

          {progressStats ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-blue-50 p-3 rounded-lg">
                  <p className="text-sm text-blue-800 font-medium">Today's Study Time</p>
                  <p className="text-xl font-bold">{progressStats.today?.minutes ? Math.round(progressStats.today.minutes) : 0} minutes</p>
                </div>
                <div className="bg-green-50 p-3 rounded-lg">
                  <p className="text-sm text-green-800 font-medium">Weekly Total</p>
                  <p className="text-xl font-bold">{progressStats.week?.minutes ? Math.round(progressStats.week.minutes) : 0} minutes</p>
                </div>
              </div>

              {progressStats.active_challenges && progressStats.active_challenges.length > 0 ? (
                <div>
                  <p className="text-sm font-medium mb-2">Active Challenges:</p>
                  <ul className="text-sm text-gray-700">
                    {progressStats.active_challenges.slice(0, 2).map(challenge => (
                      <li key={challenge.id} className="mb-1">
                        {challenge.title} - {challenge.progress_percentage}% complete
                      </li>
                    ))}
                    {progressStats.active_challenges.length > 2 && (
                      <li className="text-blue-500 text-xs">
                        +{progressStats.active_challenges.length - 2} more challenges
                      </li>
                    )}
                  </ul>
                </div>
              ) : (
                <p className="text-sm text-gray-500">No active study challenges. Create one in the Progress Dashboard!</p>
              )}

              <Link 
                to="/progress" 
                className="block w-full bg-blue-500 hover:bg-blue-600 text-white text-center py-2 px-4 rounded transition duration-200"
              >
                Track Your Progress
              </Link>
            </div>
          ) : (
            <p className="text-gray-500">No study data available yet. Start tracking your progress!</p>
          )}
        </div>
      )}

      {/* Connected Social Accounts Section */}
      <div className="bg-white p-6 rounded shadow-md mb-6">
        <h3 className="text-lg font-semibold mb-4">Connected Social Accounts</h3>

        {loadingSocial ? (
          <div className="flex justify-center py-4">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500"></div>
          </div>
        ) : (
          <div>
            {socialAccounts.length > 0 ? (
              <div className="space-y-4">
                {socialAccounts.map(account => (
                  <div key={account.provider} className="flex items-center justify-between p-3 border rounded">
                    <div className="flex items-center">
                      {account.provider === 'facebook' && (
                        <FaFacebook className="text-blue-600 text-xl mr-3" />
                      )}
                      <div>
                        <p className="font-medium capitalize">{account.provider}</p>
                        <p className="text-xs text-gray-500">
                          Connected: {new Date(account.date_connected).toLocaleDateString()}
                        </p>
                      </div>
                    </div>

                    {account.provider === 'facebook' && (
                      <button
                        onClick={handleDisconnectFacebook}
                        disabled={disconnectLoading}
                        className="text-red-500 hover:text-red-700 text-sm font-medium"
                      >
                        {disconnectLoading ? 'Disconnecting...' : 'Disconnect'}
                      </button>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500">No social accounts connected to your profile.</p>
            )}

            {socialMessage && (
              <p className={`mt-4 text-sm ${socialMessage.includes('Failed') ? 'text-red-500' : 'text-green-500'}`}>
                {socialMessage}
              </p>
            )}
          </div>
        )}
      </div>

      <div className="bg-white p-6 rounded shadow-md">
        {fetchLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <FormInput
              label="Email"
              name="email"
              type="email"
              value={formData.email}
              onChange={handleChange}
              error={formErrors.email}
              required
              className={isFieldIncomplete('email') ? 'border-yellow-400 bg-yellow-50' : ''}
              hint={isFieldIncomplete('email') ? 'This field is required for a complete profile' : ''}
            />

              <FormInput
              label="Username"
              name="username"
              value={formData.username}
              onChange={handleChange}
              error={formErrors.username}
              className={isFieldIncomplete('username') ? 'border-yellow-400 bg-yellow-50' : ''}
              hint={isFieldIncomplete('username') ? 'This field is required for a complete profile' : ''}
            />


            <FormInput
              label="First Name"
              name="firstname"
              value={formData.firstname}
              onChange={handleChange}
              error={formErrors.firstname}
              className={isFieldIncomplete('firstname') ? 'border-yellow-400 bg-yellow-50' : ''}
              hint={isFieldIncomplete('firstname') ? 'This field is required for a complete profile' : ''}
            />

            <FormInput
              label="Last Name"
              name="lastname"
              value={formData.lastname}
              onChange={handleChange}
              error={formErrors.lastname}
              className={isFieldIncomplete('lastname') ? 'border-yellow-400 bg-yellow-50' : ''}
              hint={isFieldIncomplete('lastname') ? 'This field is required for a complete profile' : ''}
            />

            <FormInput
              label="Nickname"
              name="nickname"
              value={formData.nickname}
              onChange={handleChange}
              error={formErrors.nickname}
              className={isFieldIncomplete('nickname') ? 'border-yellow-400 bg-yellow-50' : ''}
              hint={isFieldIncomplete('nickname') ? 'This field is required for a complete profile' : ''}
            />

            <div className="mb-4">
              <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="bio">
                Bio
              </label>
              <textarea
                id="bio"
                name="bio"
                value={formData.bio}
                onChange={handleChange}
                className={`shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline ${
                  isFieldIncomplete('bio') ? 'border-yellow-400 bg-yellow-50' : ''
                }`}
                rows="4"
              ></textarea>
              {formErrors.bio && <p className="text-red-500 text-xs italic">{formErrors.bio}</p>}
              {isFieldIncomplete('bio') && <p className="text-yellow-600 text-xs mt-1">This field is required for a complete profile</p>}
            </div>

            <div className="mt-6">
              <Button 
                type="submit" 
                loading={loading} 
                className="w-full"
              >
                Update Profile
              </Button>
            </div>

            <div className="mt-4">
              <Button 
                type="button" 
                onClick={handleDeleteClick} 
                className="w-full bg-red-500 hover:bg-red-600"
              >
                Delete Profile
              </Button>
            </div>

            {message && (
              <p className={`mt-4 ${message.includes('Error') ? 'text-red-500' : 'text-green-500'}`}>
                {message}
              </p>
            )}

            {/* Delete Confirmation Modal */}
            {showDeleteConfirm && (
              <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                <div className="bg-white p-6 rounded-lg shadow-lg max-w-md w-full">
                  <h3 className="text-xl font-bold mb-4">Confirm Delete</h3>
                  <p className="mb-6">Are you sure you want to delete your profile? This action cannot be undone.</p>
                  <div className="flex justify-end space-x-4">
                    <Button 
                      type="button" 
                      onClick={handleCancelDelete} 
                      className="bg-gray-300 hover:bg-gray-400 text-black"
                    >
                      Cancel
                    </Button>
                    <Button 
                      type="button" 
                      onClick={handleConfirmDelete} 
                      loading={deleteLoading} 
                      className="bg-red-500 hover:bg-red-600"
                    >
                      Delete
                    </Button>
                  </div>
                </div>
              </div>
            )}
          </form>
        )}
      </div>
    </div>
  );
}

export default Profile;
