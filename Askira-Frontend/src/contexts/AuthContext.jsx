import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { authAPI } from '../utils/api';
import adminAPI from '../services/adminAPI';
import { useNavigate, useLocation } from 'react-router-dom';
import activityLogService from '../services/activityLogService';
import { getAuthToken, isAuthenticated as checkAuth } from '../utils/auth';

// Create the authentication context
const AuthContext = createContext();

// Custom hook to use the auth context
export const useAuth = () => {
  return useContext(AuthContext);
};

// Provider component that wraps the app and makes auth object available to any child component that calls useAuth()
export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(null);
  const [role, setRole] = useState("");
  const [token, setToken] = useState(localStorage.getItem('access_token'));
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // MFA-related state
  const [mfaRequired, setMfaRequired] = useState(false);
  const [mfaMethod, setMfaMethod] = useState(null);
  const [mfaUserId, setMfaUserId] = useState(null);
  const [mfaSetupData, setMfaSetupData] = useState(null);
  const [mfaBackupCodes, setMfaBackupCodes] = useState([]);

  const navigate = useNavigate();
  const location = useLocation();
  
  // Function to handle login
  const login = async (credentials) => {

    setLoading(true);
    setError('');
    try {
      const response = await authAPI.login(credentials);
     
      // Check if MFA is required
      if (response.data.mfa_required) {
        // Set MFA-related state
        setMfaRequired(true);
        setMfaMethod(response.data.mfa_method);
        setMfaUserId(response.data.user_id);

        // Return the response without setting user or token
        return response;
      }

      // If MFA is not required or already verified, proceed with normal login
      const { access, user, role } = response.data;
      setToken(access);
      console.log("User:", user);
      setCurrentUser(user);
      setRole(role);
      console.log(access);
      localStorage.setItem('access_token', access);

      // Reset MFA state
      setMfaRequired(false);
      setMfaMethod(null);
      setMfaUserId(null);

      // Log login activity
      activityLogService.logActivity(
        'login',
        'User logged in successfully',
        { username: user.username }
      );

      return response;
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'An error occurred during login';
      if (error.response?.status === 429) {
        errorMessage = 'Too many login attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  const Adminlogin = async (credentials) => {
    setLoading(true);
    setError('');
    try {
      const response = await adminAPI.login(credentials);
      
      if (response && response.data) {
        const { access, refresh, role, username, is_staff } = response.data;
        
        // Verify this is an admin user
        if (role !== 'admin' && !is_staff) {
          throw new Error('Access denied. Admin privileges required.');
        }
        
        // Set auth state
        setToken(access);
        setRole(role);
        setCurrentUser({ username, role, is_staff });
        
        // Store tokens in localStorage
        localStorage.setItem('access_token', access);
        if (refresh) {
          localStorage.setItem('refresh_token', refresh);
        }
        localStorage.setItem('user_role', role);
        
        // Log login activity
        try {
          await activityLogService.logActivity(
            'admin_login',
            'Admin logged in successfully',
            { username }
          );
        } catch (logError) {
          console.error('Failed to log admin login:', logError);
        }
        
        return response;
      }
      
      throw new Error('Invalid response from server');
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'An error occurred during login';
      if (error.response?.status === 429) {
        errorMessage = 'Too many login attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to handle registration
  const register = async (userData) => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.register(userData);

      // Log registration activity
      activityLogService.logActivity(
        'register',
        'User registered successfully',
        { username: userData.username, email: userData.email }
      );

      return response;
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'An error occurred during registration';
      if (error.response?.status === 429) {
        errorMessage = 'Too many registration attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to handle logout
  const logout = async () => {
    setLoading(true);
    setError('');
    try {
      // Store username before logout for activity logging
      const username = currentUser?.username;

      await authAPI.logout();

      // Log logout activity before clearing user data
      if (username) {
        activityLogService.logActivity(
          'logout',
          'User logged out successfully',
          { username }
        );
      }

      setToken(null);
      setCurrentUser(null);
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('refresh'); // For backward compatibility
      localStorage.removeItem('token'); // For backward compatibility
      navigate('/login');
    } catch (error) {
      setError('Failed to logout');
    } finally {
      setLoading(false);
    }
  };

  // Function to refresh token
  const refreshToken = async () => {
    if (!token) return;

    setLoading(true);
    try {
      const response = await authAPI.refreshToken();
      const { access } = response.data;
      setToken(access);
      localStorage.setItem('access_token', access);
    } catch (error) {
      // If refresh fails, log the user out
      setToken(null);
      setCurrentUser(null);
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('refresh'); // For backward compatibility
      localStorage.removeItem('token'); // For backward compatibility
      setError('Session expired. Please login again.');
      navigate('/login');
    } finally {
      setLoading(false);
    }
  };

    // Removed automatic navigation to profile page to allow access to admin pages


  // Effect to check authentication status on mount and route changes
  useEffect(() => {
    const checkAuthStatus = async () => {
      try {
        const isAuth = await checkAuth();
        if (isAuth) {
          const user = JSON.parse(localStorage.getItem('user'));
          setCurrentUser(user);
          setRole(user?.role || '');
          setToken(localStorage.getItem('access_token'));
          
          // Redirect to dashboard if trying to access auth pages while logged in
          if (location.pathname === '/login' || location.pathname === '/register') {
            navigate('/dashboard');
          }
        } else if (location.pathname.startsWith('/admin')) {
          // Redirect to login if trying to access admin while not authenticated
          navigate('/login', { state: { from: location.pathname } });
        }
      } catch (error) {
        console.error('Auth check failed:', error);
        if (location.pathname.startsWith('/admin')) {
          navigate('/login', { state: { from: location.pathname } });
        }
      } finally {
        setLoading(false);
      }
    };

    checkAuthStatus();
  }, [token]);

  // Set up token refresh interval
  useEffect(() => {
    if (!token) return;

    // Refresh token every 15 minutes
    const refreshInterval = setInterval(refreshToken, 15 * 60 * 1000);

    return () => clearInterval(refreshInterval);
  }, [token]);

  // Global redirect for unauthenticated users
  // useEffect(() => {
  //   if (!loading && !token && !currentUser) {
  //     navigate('/login');
  //   }
  // }, [loading, token, currentUser, navigate]);

  // Function to handle Google login
  const googleLogin = async (accessToken) => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.googleLogin(accessToken);
      const { access, refresh, user } = response.data.data;
      setToken(access);
      setCurrentUser(user);
      localStorage.setItem('access_token', access);
      localStorage.setItem('refresh_token', refresh);
      return response;
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'An error occurred during Google login';
      if (error.response?.status === 429) {
        errorMessage = 'Too many login attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to handle Facebook login
  const facebookLogin = async (accessToken) => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.facebookLogin(accessToken);
      const { access, refresh, user } = response.data;
      setToken(access);
      setCurrentUser(user);
      localStorage.setItem('access_token', access);
      localStorage.setItem('refresh_token', refresh);
      return response;
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'An error occurred during Facebook login';
      if (error.response?.status === 429) {
        errorMessage = 'Too many login attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to disconnect Facebook account
  const disconnectFacebook = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.disconnectFacebook();

      // Log the activity
      activityLogService.logActivity(
        'social_disconnect',
        'User disconnected Facebook account',
        { provider: 'facebook' }
      );

      return response;
    } catch (error) {
      let errorMessage = 'An error occurred while disconnecting Facebook account';
      if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to get user's connected social accounts
  const getSocialAccounts = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.getSocialAccounts();
      return response.data;
    } catch (error) {
      let errorMessage = 'An error occurred while fetching social accounts';
      if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };


  // Function to verify MFA during login
  const verifyMfa = async (code) => {
    setLoading(true);
    setError('');
    try {
      if (!mfaRequired || !mfaUserId) {
        throw new Error('MFA verification not required or missing user ID');
      }

      const response = await authAPI.mfaLogin({
        user_id: mfaUserId,
        code: code
      });

      // Process successful MFA verification
      const { access, user } = response.data;
      setToken(access);
      setCurrentUser(user);
      localStorage.setItem('access_token', access);

      // Reset MFA state
      setMfaRequired(false);
      setMfaMethod(null);
      setMfaUserId(null);

      // Log login activity
      activityLogService.logActivity(
        'login',
        'User logged in successfully with MFA',
        { username: user.username }
      );

      return response;
    } catch (error) {
      // Use the custom error message from the interceptor if available
      let errorMessage = error.customMessage || 'Invalid verification code';
      if (error.response?.status === 429) {
        errorMessage = 'Too many verification attempts. Please try again later.';
      } else if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to start MFA setup
  const setupMfa = async (method) => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.mfaEnable({ mfa_method: method });

      // Store setup data (like TOTP secret)
      setMfaSetupData(response.data);

      return response.data;
    } catch (error) {
      let errorMessage = 'Failed to setup MFA';
      if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to verify MFA setup
  const verifyMfaSetup = async (code) => {
    setLoading(true);
    setError('');
    try {
      if (!mfaSetupData) {
        throw new Error('MFA setup not initiated');
      }

      const response = await authAPI.mfaVerify({ code });

      // Update user data to reflect MFA is now enabled
      if (currentUser) {
        setCurrentUser({
          ...currentUser,
          mfa_enabled: true,
          mfa_method: mfaSetupData.mfa_method
        });
      }

      // Reset setup data
      setMfaSetupData(null);

      // Log activity
      activityLogService.logActivity(
        'mfa_setup',
        'User enabled MFA',
        { method: mfaSetupData.mfa_method }
      );

      return response.data;
    } catch (error) {
      let errorMessage = 'Failed to verify MFA setup';
      if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to disable MFA
  const disableMfa = async (code) => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.mfaDisable({ code });

      // Update user data to reflect MFA is now disabled
      if (currentUser) {
        setCurrentUser({
          ...currentUser,
          mfa_enabled: false,
          mfa_method: null
        });
      }

      // Log activity
      activityLogService.logActivity(
        'mfa_disable',
        'User disabled MFA',
        {}
      );

      return response.data;
    } catch (error) {
      let errorMessage = 'Failed to disable MFA';
      if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Function to get MFA backup codes
  const getMfaBackupCodes = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await authAPI.mfaBackupCodes();
      setMfaBackupCodes(response.data.backup_codes);
      return response.data;
    } catch (error) {
      let errorMessage = 'Failed to get backup codes';
      if (error.response?.data?.error) {
        errorMessage = error.response.data.error;
      } else if (error.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      }
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  };

  // Effect to check for 401 errors and redirect to login
  useEffect(() => {
    if (error && (error.toLowerCase().includes('authentication credentials were not provided') || error.toLowerCase().includes('not authenticated') || error.toLowerCase().includes('401'))) {
      setTimeout(() => {
        navigate('/login');
      }, 1000);
    }
  }, [error, navigate]);

  // Create the value object that will be provided to consumers
  // Check if user is authenticated
  const isAuthenticated = useCallback(() => {
    const hasToken = !!getAuthToken();
    if (hasToken && !currentUser) {
      // If token exists but user data is not loaded, try to load it
      loadUser();
    }
    return hasToken && !!currentUser;
  }, [currentUser]);

  const value = {
    currentUser,
    role,
    token,
    loading,
    error,
    login,
    Adminlogin,
    logout,
    register,
    refreshToken,
    googleLogin,
    facebookLogin,
    disconnectFacebook,
    getSocialAccounts,
    isAuthenticated,
    // MFA-related values and functions
    mfaRequired,
    mfaMethod,
    mfaBackupCodes,
    verifyMfa,
    setupMfa,
    verifyMfaSetup,
    disableMfa,
    getMfaBackupCodes
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
}
