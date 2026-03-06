import api from '../utils/api';

/**
 * API service for user-related operations
 */
const userAPI = {
  /**
   * Get user profile
   * @returns {Promise} Promise object representing the API response
   */
  getProfile: async () => api.get('/users/profile/'),

  /**
   * Update user profile
   * @param {Object} profileData - Profile data to update
   * @returns {Promise} Promise object representing the API response
   */
  updateProfile: async (profileData) => api.put('/users/profile/me/', profileData),

  /**
   * Delete user profile
   * @returns {Promise} Promise object representing the API response
   */
  deleteProfile: async () => api.delete('/users/profile/'),

  /**
   * Get current user
   * @returns {Promise} Promise object representing the API response
   */
  getCurrentUser: async () => api.get('/users/me/'),

  /**
   * Check profile completeness
   * @returns {Promise} Promise object representing the API response
   */
  checkProfile: async () => api.get('/users/profile/check/'),

  /**
   * Get user profile statistics
   * @returns {Promise} Promise object representing the API response
   */
  getProfileStats: async () => api.get('/api/v1/progress/stats/'),

  /**
   * Login user
   * @param {Object} credentials - User credentials
   * @returns {Promise} Promise object representing the API response
   */
  login: async (credentials) => api.post('/users/login/', credentials),

  /**
   * Register user
   * @param {Object} userData - User data
   * @returns {Promise} Promise object representing the API response
   */
  register: async (userData) => api.post('/users/register/', userData),

  /**
   * Logout user
   * @returns {Promise} Promise object representing the API response
   */
  logout: async () => api.post('/users/logout/'),

  /**
   * Refresh token
   * @returns {Promise} Promise object representing the API response
   */
  refreshToken: async () => api.post('/users/token/refresh/'),

  /**
   * Reset password
   * @param {string} email - User email
   * @returns {Promise} Promise object representing the API response
   */
  resetPassword: async (email) => api.post('/users/password-reset/', { email }),

  /**
   * Confirm password reset
   * @param {Object} data - Password reset data
   * @returns {Promise} Promise object representing the API response
   */
  confirmResetPassword: async (data) => api.post('/users/password-reset/confirm/', data),

  /**
   * Verify email
   * @param {string} uidb64 - User ID
   * @param {string} token - Verification token
   * @returns {Promise} Promise object representing the API response
   */
  verifyEmail: async (uidb64, token) => api.get(`/users/verify-email/${uidb64}/${token}/`),

  /**
   * Resend verification email
   * @param {string} email - User email
   * @returns {Promise} Promise object representing the API response
   */
  resendVerificationEmail: async (email) => api.post('/users/resend-verification-email/', { email }),

  /**
   * Google login
   * @param {string} accessToken - Google access token
   * @returns {Promise} Promise object representing the API response
   */
  googleLogin: async (accessToken) => api.post('/users/login/google/', { access_token: accessToken }),

  /**
   * Facebook login
   * @param {string} accessToken - Facebook access token
   * @returns {Promise} Promise object representing the API response
   */
  facebookLogin: async (accessToken) => api.post('/users/login/facebook/', { access_token: accessToken }),

  /**
   * Disconnect Facebook account
   * Deletes the user's Facebook connection data
   * @returns {Promise} Promise object representing the API response
   */
  disconnectFacebook: async () => api.post('/users/disconnect/facebook/'),

  /**
   * Get user's connected social accounts
   * @returns {Promise} Promise object representing the API response
   */
  getSocialAccounts: async () => api.get('/users/social-accounts/'),

};

export default userAPI;
