/**
 * No-op implementation of ActivityLogService
 * This is a temporary solution until the backend activity log is properly set up
 */
class ActivityLogService {
  /**
   * No-op implementation of logActivity
   * @returns {Promise<null>}
   */
  async logActivity() {
    console.log('[ActivityLog] Activity logging is currently disabled');
    return Promise.resolve(null);
  }

  /**
   * No-op implementation of getMyActivities
   * @returns {Promise<Array>}
   */
  async getMyActivities() {
    console.log('[ActivityLog] Activity fetching is currently disabled');
    return Promise.resolve([]);
  }

  /**
   * No-op implementation of getAllActivities
   * 
   * @returns {Promise} - A promise that resolves with all activities
   */
  async getAllActivities() {
    try {
      const response = await activityLogAPI.getActivities();
      return response.data;
    } catch (error) {
      console.error('Error fetching all activities:', error);
      throw error;
    }
  }

  /**
   * Get a specific activity by ID
   * 
   * @param {string} id - The ID of the activity to get
   * @returns {Promise} - A promise that resolves with the activity
   */
  async getActivity(id) {
    try {
      const response = await activityLogAPI.getActivity(id);
      return response.data;
    } catch (error) {
      console.error(`Error fetching activity ${id}:`, error);
      throw error;
    }
  }
}

// Create a singleton instance
const activityLogService = new ActivityLogService();

export default activityLogService;