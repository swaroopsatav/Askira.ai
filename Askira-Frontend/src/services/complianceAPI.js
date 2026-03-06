import api from '../utils/api';

/**
 * API service for compliance-related operations
 */
const complianceAPI = {
    /**
     * Get compliance status
     * @returns {Promise} Promise object representing the API response
     */
    getComplianceStatus: async () => api.get('/compliance/status/'),

    /**
     * Get compliance reports
     * @returns {Promise} Promise object representing the API response
     */
    getComplianceReports: async () => api.get('/compliance/reports/'),

    /**
     * Get a specific compliance report
     * @param {string} id - Report ID
     * @returns {Promise} Promise object representing the API response
     */
    getComplianceReport: async (id) => api.get(`/compliance/reports/${id}/`),

    /**
     * Generate a new compliance report
     * @param {Object} data - Report parameters
     * @returns {Promise} Promise object representing the API response
     */
    generateComplianceReport: async (data) => api.post('/compliance/reports/generate/', data),

    /**
     * Get audit logs
     * @param {Object} params - Query parameters (start_date, end_date, user, action_type)
     * @returns {Promise} Promise object representing the API response
     */
    getAuditLogs: async (params) => api.get('/compliance/audit-logs/', { params }),

    /**
     * Get data retention policies
     * @returns {Promise} Promise object representing the API response
     */
    getDataRetentionPolicies: async () => api.get('/compliance/data-retention/'),

    /**
     * Update a data retention policy
     * @param {string} id - Policy ID
     * @param {Object} data - Policy data to update
     * @returns {Promise} Promise object representing the API response
     */
    updateDataRetentionPolicy: async (id, data) => api.patch(`/compliance/data-retention/${id}/`, data),

    /**
     * Get GDPR compliance status
     * @returns {Promise} Promise object representing the API response
     */
    getGDPRStatus: async () => api.get('/compliance/gdpr/status/'),

    /**
     * Process a data subject request (GDPR)
     * @param {Object} data - Request data (request_type, user_email, details)
     * @returns {Promise} Promise object representing the API response
     */
    processDataSubjectRequest: async (data) => api.post('/compliance/gdpr/data-subject-request/', data),

    /**
     * Get data breach notifications
     * @returns {Promise} Promise object representing the API response
     */
    getDataBreachNotifications: async () => api.get('/compliance/data-breach/'),

    /**
     * Create a data breach notification
     * @param {Object} data - Notification data (severity, description, affected_users, remediation_steps)
     * @returns {Promise} Promise object representing the API response
     */
    createDataBreachNotification: async (data) => api.post('/compliance/data-breach/', data)
};

export default complianceAPI;