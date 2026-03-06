import axios from 'axios';
import { getAuthToken, getRefreshToken, setAuthTokens, clearAuthTokens } from './auth';

// Default API URL for development
let API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
// Ensure API_URL doesn't end with a slash to avoid double slashes
API_URL = API_URL.endsWith('/') ? API_URL.slice(0, -1) : API_URL;

// Remove any trailing /api/v1 from the URL to prevent duplicates when we add it back
API_URL = API_URL.replace(/\/api\/v1$/, '');

// Add /api/v1 to the base URL since all our API endpoints are under this path
API_URL = `${API_URL}/api/v1`;

console.log('API URL:', API_URL);

// Create an axios instance with default configuration
const api = axios.create({
    baseURL: API_URL,
    withCredentials: true, // Required for cookies and CSRF
    headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
    },
    xsrfCookieName: 'csrftoken',
    xsrfHeaderName: 'X-CSRFToken',
    withXSRFToken: true,
});

// Set default headers for all requests
api.defaults.headers.common['X-Requested-With'] = 'XMLHttpRequest';

// Authentication and user-related API functions - defined early to avoid reference errors
export const authAPI = {
    // Authentication
    login: (credentials) => api.post('/users/login/', credentials),
    register: (userData) => api.post('/users/register/', userData),
    logout: () => api.post('/users/logout/'),
    refreshToken: () => api.post('/users/token/refresh/'),
    
    // Email verification
    verifyEmail: (uidb64, token) => api.get(`/users/verify-email/${uidb64}/${token}/`),
    resendVerificationEmail: (email) => api.post('/users/resend-verification-email/', { email }),
    
    // Password reset
    resetPassword: (email) => api.post('/users/password-reset/', { email }),
    verifyResetToken: (uidb64, token) => api.get(`/users/password-reset/verify/${uidb64}/${token}/`),
    confirmResetPassword: (data) => {
        const { uidb64, token, password, re_password } = data;
        return api.post(`/users/password-reset/confirm/${uidb64}/${token}/`, {
            password,
            re_password
        });
    },

    // Profile management
    getProfile: () => api.get('/users/profile/'),
    updateProfile: (profileData) => api.put('/users/profile/me/', profileData),
    deleteProfile: () => api.delete('/users/profile/'),
    getCurrentUser: () => api.get('/users/me/'),
    checkProfile: () => api.get('/users/profile/check/'),
    fetchprofilestats: () => api.get('/progress/stats/'),

    // MFA (Multi-Factor Authentication)
    mfaEnable: (data) => api.post('/users/mfa/enable/', data),
    mfaVerify: (data) => api.post('/users/mfa/verify/', data),
    mfaDisable: (data) => api.post('/users/mfa/disable/', data),
    mfaLogin: (data) => api.post('/users/mfa/login/', data),
    mfaBackupCodes: () => api.get('/users/mfa/backup-codes/'),
    mfaQrCode: (secret) => api.get(`/users/mfa/qrcode/?secret=${secret}`),
    mfaStatus: () => api.get('/users/mfa/status/'),

    // Social authentication
    googleLogin: (accessToken) => api.post('/users/login/google/', { access_token: accessToken }),
    facebookLogin: (accessToken) => api.post('/users/login/facebook/', { access_token: accessToken }),
    disconnectFacebook: () => api.post('/users/disconnect/facebook/'),
    deleteFacebookPageData: () => api.post('/users/facebook-page-data-deletion/'),
    getSocialAccounts: () => api.get('/users/social-accounts/'),
};

// Regular chat API functions
// export const chatAPI = { ... }

// Gemini Chat API functions
export const geminiChatAPI = {
    startSession: async () => {
        console.log('Starting new Gemini chat session...');
        try {
            const response = await api.get('/gemini_chat/sessions/start/');
            console.log('Session started successfully:', response.data);
            return response;
        } catch (error) {
            console.error('Error starting Gemini session:', {
                message: error.message,
                status: error.response?.status,
                data: error.response?.data,
                config: {
                    url: error.config?.url,
                    method: error.config?.method,
                    headers: error.config?.headers
                }
            });
            throw error;
        }
    },
    sendMessage: async (message, sessionId) => {
        try {
            return await api.post('/gemini_chat/chat/', { 
                session_id: sessionId, 
                message 
            });
        } catch (error) {
            console.error('Error sending message:', {
                message: error.message,
                status: error.response?.status,
                data: error.response?.data
            });
            throw error;
        }
    },
    emailTranscript: async (sessionId) => {
        try {
            return await api.post('/gemini_chat/sessions/email-transcript/', { 
                session_id: sessionId 
            });
        } catch (error) {
            console.error('Error emailing transcript:', error);
            throw error;
        }
    },
    getSessions: async () => {
        try {
            return await api.get('/gemini_chat/sessions/');
        } catch (error) {
            console.error('Error fetching sessions:', error);
            throw error;
        }
    },
    getSession: async (sessionId) => {
        try {
            return await api.get(`/gemini_chat/sessions/${sessionId}/`);
        } catch (error) {
            console.error('Error fetching session:', error);
            throw error;
        }
    }
};


// Activity log API functions
export const activityLogAPI = {
    // Get all activities (admin only)
    getActivities: () => api.get('/activity-log/activities/'),

    // Get current user's activities
    getMyActivities: () => api.get('/activity-log/activities/my_activities/'),

    // Log a new activity
    logActivity: (activityData) => api.post('/activity-log/activities/log_activity/', activityData),

    // Get a specific activity by ID
    getActivity: (id) => api.get(`/activity-log/activities/${id}/`),
};

// Focus Training API functions
export const focusTrainingAPI = {
    // Assessments
    getAssessments: () => api.get('/focus-training/assessments/'),
    getLatestAssessment: () => api.get('/focus-training/assessments/latest/'),
    createAssessment: (assessmentData) => api.post('/focus-training/assessments/', assessmentData),
    getAssessment: (id) => api.get(`/focus-training/assessments/${id}/`),
    updateAssessment: (id, assessmentData) => api.put(`/focus-training/assessments/${id}/`, assessmentData),
    deleteAssessment: (id) => api.delete(`/focus-training/assessments/${id}/`),

    // Exercises
    getExercises: () => api.get('/focus-training/exercises/'),
    getExercisesByType: () => api.get('/focus-training/exercises/by_type/'),
    getExercisesByDifficulty: () => api.get('/focus-training/exercises/by_difficulty/'),
    getRecommendedExercises: () => api.get('/focus-training/exercises/recommended/'),
    getExercise: (id) => api.get(`/focus-training/exercises/${id}/`),

    // Sessions
    getSessions: () => api.get('/focus-training/sessions/'),
    createSession: (sessionData) => api.post('/focus-training/sessions/', sessionData),
    getSession: (id) => api.get(`/focus-training/sessions/${id}/`),
    updateSession: (id, sessionData) => api.put(`/focus-training/sessions/${id}/`, sessionData),
    deleteSession: (id) => api.delete(`/focus-training/sessions/${id}/`),
    completeSession: (id, feedbackData) => api.post(`/focus-training/sessions/${id}/complete/`, feedbackData),
    getSessionStats: () => api.get('/focus-training/sessions/stats/'),

    // Training Plans
    getPlans: () => api.get('/focus-training/plans/'),
    getActivePlans: () => api.get('/focus-training/plans/active/'),
    createPlan: (planData) => api.post('/focus-training/plans/', planData),
    getPlan: (id) => api.get(`/focus-training/plans/${id}/`),
    updatePlan: (id, planData) => api.put(`/focus-training/plans/${id}/`, planData),
    deletePlan: (id) => api.delete(`/focus-training/plans/${id}/`),
    addExerciseToPlan: (planId, exerciseData) => api.post(`/focus-training/plans/${planId}/add_exercise/`, exerciseData),
    removeExerciseFromPlan: (planId, planExerciseId) => api.delete(`/focus-training/plans/${planId}/remove_exercise/`, { data: { plan_exercise_id: planExerciseId } }),
    updatePlanStatus: (planId, status) => api.post(`/focus-training/plans/${planId}/update_status/`, { status }),
    generatePlan: () => api.get('/focus-training/plans/generate_plan/'),
};

// Function to get CSRF token from cookie, meta tag, or fetch from server
const getCsrfToken = async () => {
  // First try to get from cookie
  const cookieMatch = document.cookie.match(/csrftoken=([^;]+)/);
  if (cookieMatch) {
    return cookieMatch[1];
  }

  // Then try to get from meta tag
  const metaTag = document.querySelector('meta[name="csrf-token"]');
  if (metaTag) {
    return metaTag.getAttribute('content');
  }

  // If not found, try to fetch from the server
  try {
    const response = await axios.get(`${API_URL}/csrf/`, {
      withCredentials: true,
      skipAuthRefresh: true
    });

    if (response.data && response.data.csrfToken) {
      const token = response.data.csrfToken;
      
      // Set the cookie for future use
      document.cookie = `csrftoken=${token}; Path=/; SameSite=Lax`;
      
      // Also update the meta tag if it exists
      const metaTag = document.querySelector('meta[name="csrf-token"]');
      if (!metaTag) {
        const newMeta = document.createElement('meta');
        newMeta.name = 'csrf-token';
        newMeta.content = token;
        document.head.appendChild(newMeta);
      } else {
        metaTag.setAttribute('content', token);
      }
      
      // Store in localStorage as fallback
      try {
        localStorage.setItem('csrf_token', token);
      } catch (e) {
        console.warn('Could not store CSRF token in localStorage:', e);
      }
      
      return token;
    }
  } catch (error) {
    console.error('Error fetching CSRF token:', error);
  }
  
  console.warn('CSRF token not found');
  return '';
}
// Request interceptor to add auth token to requests
api.interceptors.request.use(
  async (config) => {
    // Skip for external URLs or requests without URL
    if (!config.url || (config.url.startsWith('http') && !config.url.startsWith(API_URL))) {
      return config;
    }

    // Skip for token refresh to prevent loops
    if (config.skipAuthRefresh) {
      return config;
    }

    // Get the auth token
    const token = getAuthToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    // Add CSRF token for non-GET requests
    if (config.method !== 'get' && config.method !== 'GET') {
      const csrfToken = await getCsrfToken();
      if (csrfToken) {
        config.headers['X-CSRFToken'] = csrfToken;
      }
    }

    // Add common headers
    config.headers['Accept'] = 'application/json';
    config.headers['Content-Type'] = config.headers['Content-Type'] || 'application/json';
    config.headers['X-Requested-With'] = 'XMLHttpRequest';

    return config;
  },
  (error) => {
    console.error('Request interceptor error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => {
    // Log successful responses in development
    if (process.env.NODE_ENV === 'development') {
      console.log(`[${response.status}] ${response.config.method?.toUpperCase()} ${response.config.url}`, {
        data: response.data,
        headers: response.headers
      });
      
      // Update CSRF token if provided in response
      const csrfToken = response.headers['x-csrftoken'] || response.headers['X-CSRFToken'];
      if (csrfToken) {
        document.cookie = `csrftoken=${csrfToken}; Path=/; SameSite=Lax`;
      }
    }
    return response;
  },
  async (error) => {
    // Handle network errors
    if (!error.response) {
      console.error('Network Error:', error.message);
      return Promise.reject({
        ...error,
        customMessage: 'Network error. Please check your internet connection.'
      });
    }

    const { status, data, config: originalRequest } = error.response;
    
    // Log the error for debugging
    console.error(`[${status}] ${originalRequest.method?.toUpperCase()} ${originalRequest.url}`, {
      error: data,
      headers: error.response.headers
    });

    // Handle CSRF token errors (403)
    if (status === 403) {
      const csrfToken = error.response.headers['x-csrftoken'] || error.response.headers['X-CSRFToken'];
      if (csrfToken) {
        // Update CSRF token and retry the request
        document.cookie = `csrftoken=${csrfToken}; Path=/; SameSite=Lax`;
        return api(originalRequest);
      }
    }

    // Handle token expiration (401)
    if (status === 401) {
      // Skip if this is a login or token refresh request
      const isAuthRequest = [
        '/users/login',
        '/users/token/refresh',
        '/admin-api/login',
        '/admin-api/token',
        '/auth',
        '/token'
      ].some(path => originalRequest.url.includes(path));

      if (isAuthRequest) {
        return Promise.reject(error);
      }

      // Don't retry if we've already tried to refresh the token
      if (originalRequest._retry) {
        return Promise.reject(error);
      }

      // Mark this request as a retry
      originalRequest._retry = true;

      try {
        // Try to refresh the token
        const refreshToken = getRefreshToken();
        if (!refreshToken) {
          throw new Error('No refresh token available');
        }

        const response = await axios.post(
          `${API_URL}/users/token/refresh/`,
          { refresh: refreshToken },
          { 
            headers: { 
              'Content-Type': 'application/json',
              'X-Requested-With': 'XMLHttpRequest',
              'Accept': 'application/json'
            },
            skipAuthRefresh: true,
            withCredentials: true
          }
        );

        if (response.data && response.data.access) {
          console.log('Token refresh successful');
          const { access, refresh } = response.data;
          
          // Store the new tokens
          setAuthTokens(access, refresh || refreshToken, true);
          
          // Update the Authorization header with the new token
          originalRequest.headers.Authorization = `Bearer ${access}`;
          
          // Retry the original request
          return api(originalRequest);
        } else {
          throw new Error('Invalid response from token refresh');
        }
      } catch (refreshError) {
        console.error('Token refresh failed:', refreshError);
        
        // Clear auth state on refresh failure
        clearAuthTokens();
        
        // Only redirect if we're not already on a login page
        const currentPath = window.location.pathname;
        if (!currentPath.includes('login')) {
          // Use a timeout to prevent blocking the error handling
          setTimeout(() => {
            window.location.href = '/admin/login?session_expired=1';
          }, 100);
        }
        
        return Promise.reject(refreshError);
      }
    }

    // For 403 Forbidden (but not CSRF), redirect to login
    if (status === 403) {
      const currentPath = window.location.pathname;
      if (!currentPath.includes('login')) {
        setTimeout(() => {
          window.location.href = '/admin/login?unauthorized=1';
        }, 100);
      }
    }

    // For other errors, just reject with the error
    return Promise.reject(error);
  }
);

// Function to refresh the auth token
const refreshAuthToken = async () => {
  console.log('Attempting to refresh token...');
  const refreshToken = getRefreshToken();
  
  if (!refreshToken) {
    console.error('No refresh token available');
    clearAuthTokens();
    throw new Error('Your session has expired. Please log in again.');
  }
  
  try {
    const response = await axios.post(
      `${API_URL}/users/token/refresh/`,
      { refresh: refreshToken },
      { 
        headers: { 
          'Content-Type': 'application/json',
          'X-Requested-With': 'XMLHttpRequest',
          'Accept': 'application/json'
        },
        skipAuthRefresh: true,
        withCredentials: true
      }
    );
    
    if (response.data && response.data.access) {
      console.log('Token refresh successful');
      const { access, refresh } = response.data;
      
      // Store the new tokens
      setAuthTokens(
        access,
        refresh || refreshToken, // Use new refresh token if provided, else keep the old one
        true // Always remember refresh token
      );
      
      return access;
    } else {
      throw new Error('Invalid response from token refresh');
    }
  } catch (error) {
    console.error('Token refresh failed:', error);
    
    // Clear invalid tokens on 401 or 400 errors
    if (error.response && (error.response.status === 401 || error.response.status === 400)) {
      clearAuthTokens();
      
      // Only redirect if we're not already on a login page
      const currentPath = window.location.pathname;
      if (!currentPath.includes('login')) {
        // Use a timeout to prevent blocking the error handling
        setTimeout(() => {
          window.location.href = '/admin/login?session_expired=1';
        }, 100);
      }
    }
    
    throw new Error('Your session has expired. Please log in again.');
  }
};

// Handle CSRF token refresh errors
const handleCsrfError = (error) => {
  console.error('Failed to refresh CSRF token:', error);
  
  // If we can't get a new CSRF token, redirect to login
  if (!window.location.pathname.includes('login')) {
    window.location.href = '/login';
  }
  
  return Promise.reject({
    ...error,
    customMessage: 'Session expired. Please refresh the page and try again.'
  });
};

// Handle 401 Unauthorized errors (token expired)
const handleUnauthorizedError = (error) => {
  const { status, config: originalRequest } = error.response;
  
  // Don't retry if this is a login or token refresh request to avoid infinite loops
  const isAuthRequest = [
    '/users/login/',
    '/users/token/refresh/',
    '/users/token/verify/',
    '/users/token/'
  ].some(path => originalRequest.url.includes(path));
  
  if (isAuthRequest || originalRequest._retry) {
    console.log('Not retrying auth request:', originalRequest.url);
    return Promise.reject(error);
  }
  
  // Mark this request as retried
  originalRequest._retry = true;
  
  // Try to refresh the token
  return refreshAuthToken()
    .then(token => {
      // Update the Authorization header with the new token
      originalRequest.headers.Authorization = `Bearer ${token}`;
      // Retry the original request
      return api(originalRequest);
    })
    .catch(refreshError => {
      console.error('Token refresh failed:', refreshError);
      clearAuthTokens();
      
      // Redirect to login page if not already there
      if (!window.location.pathname.includes('login')) {
        window.location.href = '/login?session_expired=1';
      }
      
      return Promise.reject({
        ...refreshError,
        customMessage: 'Your session has expired. Please log in again.'
      });
    });
};

// Response interceptor
api.interceptors.response.use(
  response => response,
  error => {
    if (!error.response) {
      // Network error
      console.error('Network Error:', error.message);
      return Promise.reject({
        ...error,
        customMessage: 'Network error. Please check your internet connection.'
      });
    }

    const { status } = error.response;

    // Handle CSRF token errors (403)
    if (status === 403) {
      return handleCsrfError(error);
    }

    // Handle 401 Unauthorized
    if (status === 401) {
      return handleUnauthorizedError(error);
    }

    // For other errors, just reject with the error
    return Promise.reject(error);
  }
);

// Error handling is now managed by the response interceptor above

// Helper function to create consistent error objects
const createApiError = (error, status) => {
  let errorMessage = 'An error occurred';
  let errorDetails = null;
  const { data } = error.response || {};

  // Handle different error response formats
  if (data) {
    // Django REST framework format
    if (data.detail) {
      errorMessage = data.detail;
    } 
    // DRF validation error format
    else if (data.errors) {
      errorMessage = 'Validation error';
      errorDetails = data.errors;
    }
    // Simple message format
    else if (data.message) {
      errorMessage = data.message;
    }
    // Object with error messages
    else if (typeof data === 'object') {
      errorMessage = 'Validation error';
      errorDetails = data;
    }
  } else if (error.message) {
    errorMessage = error.message;
  }

  // Create error object with consistent structure
  const apiError = new Error(errorMessage);
  apiError.name = 'APIError';
  apiError.status = status;
  apiError.details = errorDetails;
  apiError.originalError = error;
  
  // Add custom message for common error statuses
  if (status >= 500) {
    apiError.customMessage = 'Server error. Please try again later.';
  } else if (status === 404) {
    apiError.customMessage = 'The requested resource was not found.';
  } else if (status === 400) {
    apiError.customMessage = 'Invalid request. Please check your input.';
  } else {
    apiError.customMessage = errorMessage;
  }
  
  return apiError;
};

// Response interceptor for handling errors
api.interceptors.response.use(
  response => response,
  error => {
    if (!error.response) {
      // Network error
      console.error('Network Error:', error.message);
      return Promise.reject({
        ...error,
        customMessage: 'Network error. Please check your internet connection.'
      });
    }

    const { status } = error.response;

    // Handle CSRF token errors (403)
    if (status === 403) {
      return handleCsrfError(error);
    }

    // Handle 401 Unauthorized
    if (status === 401) {
      return handleUnauthorizedError(error);
    }

    // For other errors, create a consistent error object
    const apiError = createApiError(error, status);
    return Promise.reject(apiError);
  }
);

// Authentication and user-related API functions are defined at the top of the file

// Add getCsrfToken to the api object
api.getCsrfToken = getCsrfToken;

// Export the axios instance for other uses
export default api;

// Named exports
export { 
  api,
  getCsrfToken 
};
