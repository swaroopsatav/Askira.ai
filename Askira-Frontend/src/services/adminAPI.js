import api from '../utils/api'; // Axios instance with interceptors
import { getAuthToken, getRefreshToken, setAuthTokens } from '../utils/auth';

/**
 * Admin API functions for user, chat, AI, dashboard, reports, forum, and authentication.
 */
const adminAPI = {
  // ===== USER MANAGEMENT =====
  getUsers: (filters = {}) => {
    const token = getAuthToken();
    return api.get('/admin-api/users/', { 
      params: filters,
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });
  },
  getUser: (userId) => api.get(`/admin-api/users/${userId}/`),
  createUser: (userData) => api.post('/admin-api/users/', userData),
  updateUser: (userId, userData) => api.put(`/admin-api/users/${userId}/`, userData),
  patchUser: (userId, userData) => api.patch(`/admin-api/users/${userId}/`, userData),
  deleteUser: (userId) => api.delete(`/admin-api/users/${userId}/`),
  login: async (credentials) => {
    try {
      const response = await api.post('/admin-api/login/', credentials, {
        skipAuthRefresh: true // Prevent automatic token refresh for login
      });
      
      if (response.data && response.data.access) {
        // Store tokens using our auth utility
        setAuthTokens(
          response.data.access,
          response.data.refresh,
          credentials.rememberMe !== false // Default to true if not specified
        );
      }
      
      return response;
    } catch (error) {
      console.error('Login failed:', error);
      // Clear any partial auth state on login failure
      if (error.response && error.response.status === 401) {
        throw new Error('Invalid username or password');
      }
      throw error;
    }
  },

  // ===== DASHBOARD =====
  getDashboardData: () => {
    const token = getAuthToken();
    return api.get('/admin-api/dashboard/', {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    });
  },

  // ===== AI PARAMETERS =====
  getAIParameters: () => api.get('/admin-api/ai-parameters/'),
  updateAIParameters: (parametersData) => api.put('/admin-api/ai-parameters/', parametersData),
  getAIChatLogs: (filters = {}) => api.get('/admin-api/ai-chat-logs/', { params: filters }),

  // ===== STATIC PAGES =====
  getStaticPages: (filters = {}) => api.get('/admin-api/static-pages/', { params: filters }),
  getStaticPage: (pageId) => api.get(`/admin-api/static-pages/${pageId}/`),
  createStaticPage: (pageData) => api.post('/admin-api/static-pages/', pageData),
  updateStaticPage: (pageId, pageData) => api.put(`/admin-api/static-pages/${pageId}/`, pageData),
  deleteStaticPage: (pageId) => api.delete(`/admin-api/static-pages/${pageId}/`),

  // ===== REPORTS =====
  getReport: (reportType, startDate, endDate, groupBy = 'month') => {
    const params = { report_type: reportType, start_date: startDate, end_date: endDate, group_by: groupBy };
    return api.get('/admin/reports/', { params });
  },

  // ===== FORUM REPORTS =====
  getForumReports: (filters = {}) => api.get('/admin/forum/reports/', { params: filters }),
  getForumReportDetail: (reportId) => api.get(`/admin/forum/reports/${reportId}/`),
  updateForumReport: (reportId, reportData) => api.put(`/admin/forum/reports/${reportId}/`, reportData),

  // ===== FORUM CONTENT =====
  getForumContent: (filters = {}) => api.get('/admin/forum/content/', { params: filters }),
  getForumContentDetail: (contentId) => api.get(`/admin/forum/content/${contentId}/`),
  updateForumContent: (contentId, contentData) => api.put(`/admin/forum/content/${contentId}/`, contentData),

  // ===== FORUM BANS =====
  getForumBans: (filters = {}) => api.get('/admin/forum/bans/', { params: filters }),
  getForumBanDetail: (banId) => api.get(`/admin/forum/bans/${banId}/`),
  updateForumBan: (banId, banData) => api.put(`/admin/forum/bans/${banId}/`, banData),

  // ===== ADMIN AUTH =====
  getToken: async (credentials) => {
    const response = await api.post('/admin-api/token/', credentials, {
      skipAuthRefresh: true
    });
    
    if (response.data && response.data.access) {
      setAuthTokens(
        response.data.access,
        response.data.refresh,
        credentials.rememberMe !== false
      );
    }
    
    return response;
  },
  refreshToken: async (refreshToken) => {
    try {
      const response = await api.post(
        '/admin-api/token/refresh/', 
        { refresh: refreshToken },
        { skipAuthRefresh: true }
      );
      
      if (response.data && response.data.access) {
        setAuthTokens(
          response.data.access,
          response.data.refresh || refreshToken, // Use new refresh token if provided, else keep the old one
          true // Always remember refresh token
        );
      }
      
      return response;
    } catch (error) {
      console.error('Token refresh failed:', error);
      // Clear invalid tokens
      if (error.response && (error.response.status === 401 || error.response.status === 400)) {
        clearAuthTokens();
      }
      throw error;
    }
  },

  // ===== SUBSCRIPTION PLANS =====
  getPlans: () => api.get('/plans/')
};

export default adminAPI;
