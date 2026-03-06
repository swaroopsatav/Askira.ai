import api from '../utils/api';

/**
 * API service for forum-related operations
 */
const forumAPI = {
    /**
     * Get all forum categories
     * @returns {Promise} Promise object representing the API response
     */
    getCategories: async () => api.get('/forum/categories/'),

    /**
     * Get a specific forum category
     * @param {string} id - Category ID
     * @returns {Promise} Promise object representing the API response
     */
    getCategory: async (id) => api.get(`/forum/categories/${id}/`),

    /**
     * Create a new category
     * @param {Object} data - Category data (name, description, order)
     * @returns {Promise} Promise object representing the API response
     */
    createCategory: async (data) => api.post('/forum/categories/', data),

    /**
     * Update a category
     * @param {string} id - Category ID
     * @param {Object} data - Category data to update
     * @returns {Promise} Promise object representing the API response
     */
    updateCategory: async (id, data) => api.patch(`/forum/categories/${id}/`, data),

    /**
     * Delete a category
     * @param {string} id - Category ID
     * @returns {Promise} Promise object representing the API response
     */
    deleteCategory: async (id) => api.delete(`/forum/categories/${id}/`),

    /**
     * Get all threads
     * @param {Object} params - Query parameters (category, author, is_pinned)
     * @returns {Promise} Promise object representing the API response
     */
    getThreads: async (params) => api.get('/forum/threads/', { params }),

    /**
     * Get a specific thread
     * @param {string} id - Thread ID
     * @returns {Promise} Promise object representing the API response
     */
    getThread: async (id) => api.get(`/forum/threads/${id}/`),

    /**
     * Create a new thread
     * @param {Object} data - Thread data (title, content, category)
     * @returns {Promise} Promise object representing the API response
     */
    createThread: async (data) => api.post('/forum/threads/', data),

    /**
     * Update a thread
     * @param {string} id - Thread ID
     * @param {Object} data - Thread data to update
     * @returns {Promise} Promise object representing the API response
     */
    updateThread: async (id, data) => api.patch(`/forum/threads/${id}/`, data),

    /**
     * Delete a thread
     * @param {string} id - Thread ID
     * @returns {Promise} Promise object representing the API response
     */
    deleteThread: async (id) => api.delete(`/forum/threads/${id}/`),

    /**
     * Like or unlike a thread
     * @param {string} id - Thread ID
     * @returns {Promise} Promise object representing the API response
     */
    likeThread: async (id) => api.post(`/forum/threads/${id}/like/`),

    /**
     * Get replies for a thread
     * @param {string} threadId - Thread ID
     * @returns {Promise} Promise object representing the API response
     */
    getReplies: async (threadId) => api.get('/forum/replies/', { params: { thread: threadId } }),

    /**
     * Create a new reply
     * @param {Object} data - Reply data (thread, content)
     * @returns {Promise} Promise object representing the API response
     */
    createReply: async (data) => api.post('/forum/replies/', data),

    /**
     * Update a reply
     * @param {string} id - Reply ID
     * @param {Object} data - Reply data to update
     * @returns {Promise} Promise object representing the API response
     */
    updateReply: async (id, data) => api.patch(`/forum/replies/${id}/`, data),

    /**
     * Delete a reply
     * @param {string} id - Reply ID
     * @returns {Promise} Promise object representing the API response
     */
    deleteReply: async (id) => api.delete(`/forum/replies/${id}/`),

    /**
     * Like or unlike a reply
     * @param {string} id - Reply ID
     * @returns {Promise} Promise object representing the API response
     */
    likeReply: async (id) => api.post(`/forum/replies/${id}/like/`),

    /**
     * Report a thread or reply
     * @param {Object} data - Report data (content_type, thread/reply, reason, details)
     * @returns {Promise} Promise object representing the API response
     */
    createReport: async (data) => api.post('/forum/reports/', data),

    /**
     * Get reports created by the current user
     * @returns {Promise} Promise object representing the API response
     */
    getMyReports: async () => api.get('/forum/reports/my_reports/'),

    /**
     * Get all reports (admin only)
     * @returns {Promise} Promise object representing the API response
     */
    getAllReports: async () => api.get('/forum/reports/'),

    /**
     * Update a report status (admin only)
     * @param {string} id - Report ID
     * @param {Object} data - Report data to update (status)
     * @returns {Promise} Promise object representing the API response
     */
    updateReport: async (id, data) => api.patch(`/forum/reports/${id}/`, data),

    /**
     * Ban a user (admin only)
     * @param {Object} data - Ban data (user, reason, end_date)
     * @returns {Promise} Promise object representing the API response
     */
    banUser: async (data) => api.post('/forum/bans/', data),

    /**
     * Get all user bans (admin only)
     * @returns {Promise} Promise object representing the API response
     */
    getUserBans: async () => api.get('/forum/bans/'),

    /**
     * Activate a ban (admin only)
     * @param {string} id - Ban ID
     * @returns {Promise} Promise object representing the API response
     */
    activateBan: async (id) => api.post(`/forum/bans/${id}/activate/`),

    /**
     * Deactivate a ban (admin only)
     * @param {string} id - Ban ID
     * @returns {Promise} Promise object representing the API response
     */
    deactivateBan: async (id) => api.post(`/forum/bans/${id}/deactivate/`),

    /**
     * Get forum activity analytics (admin only)
     * @param {number} days - Number of days to include in analytics (default: 30)
     * @returns {Promise} Promise object representing the API response
     */
    getAnalytics: async (days = 30) => api.get('/forum/threads/analytics/', { params: { days } })
};

export default forumAPI;
