import api from '../utils/api';

/**
 * API service for subscription and payment-related operations
 */
const subscriptionAPI = {
  /**
   * Get all subscription plans
   * @returns {Promise} Promise object representing the API response
   */
  getPlans: async () => api.get('subscriptions/plans/'),

  /**
   * Get a specific subscription plan by ID
   * @param {string} id - Plan ID
   * @returns {Promise} Promise object representing the API response
   */
  getPlan: async (id) => api.get(`subscriptions/plans/${id}/`),

  /**
   * Get current subscription
   * @returns {Promise} Promise object representing the API response
   */
  getCurrentSubscription: async () => api.get('subscriptions/subscriptions/current/'),

  /**
   * Create checkout session for subscription
   * @param {Object} data - Checkout data (plan_id, coupon_code, success_url, cancel_url)
   * @returns {Promise} Promise object representing the API response
   */
// ✅ correct
  createCheckout: async (selectedPlan) => api.post('subscriptions/checkout/session', { plan: selectedPlan }),

  /**
   * Cancel subscription
   * @param {string} id - Subscription ID
   * @returns {Promise} Promise object representing the API response
   */
  cancelSubscription: async (id) => api.post(`subscriptions/subscriptions/${id}/cancel/`),

  /**
   * Apply a coupon to an existing subscription
   * @param {string} id - Subscription ID
   * @param {string} couponCode - Coupon code to apply
   * @returns {Promise} Promise object representing the API response
   */
  applyCoupon: async (id, couponCode) => api.post(`subscriptions/subscriptions/${id}/apply_coupon/`, { coupon_code: couponCode }),

  /**
   * Remove a coupon from an existing subscription
   * @param {string} id - Subscription ID
   * @returns {Promise} Promise object representing the API response
   */
  removeCoupon: async (id) => api.post(`subscriptions/subscriptions/${id}/remove_coupon/`),

  /**
   * Validate coupon code
   * @param {string} code - Coupon code
   * @param {string} planId - Optional plan ID to check if the coupon is applicable to a specific plan
   * @returns {Promise} Promise object representing the API response
   */
  validateCoupon: async (code, planId) => {
    const url = planId 
      ? `subscriptions/coupons/validate/?code=${code}&plan_id=${planId}`
      : `subscriptions/coupons/validate/?code=${code}`;
    return api.get(url);
  },

  /**
   * Get payment methods for the current user
   * @returns {Promise} Promise object representing the API response
   */
  getPaymentMethods: async () => api.get('subscriptions/payment-methods/'),

  /**
   * Add a new payment method
   * @param {Object} data - Payment method data
   * @returns {Promise} Promise object representing the API response
   */
  addPaymentMethod: async (data) => api.post('subscriptions/payment-methods/', data),

  /**
   * Update a payment method
   * @param {string} id - Payment method ID
   * @param {Object} data - Updated payment method data
   * @returns {Promise} Promise object representing the API response
   */
  updatePaymentMethod: async (id, data) => api.put(`subscriptions/payment-methods/${id}/`, data),

  /**
   * Delete a payment method
   * @param {string} id - Payment method ID
   * @returns {Promise} Promise object representing the API response
   */
  deletePaymentMethod: async (id) => api.delete(`subscriptions/payment-methods/${id}/`),

  /**
   * Set a payment method as default
   * @param {string} id - Payment method ID
   * @returns {Promise} Promise object representing the API response
   */
  setDefaultPaymentMethod: async (id) => api.post(`subscriptions/payment-methods/${id}/set-default/`),

  /**
   * Get payment history for the current user
   * @returns {Promise} Promise object representing the API response
   */
  getPaymentHistory: async () => api.get('subscriptions/payments/'),

  /**
   * Preview a plan change to see the effects before applying
   * @param {string} currentSubscriptionId - Current subscription ID
   * @param {string} newPlanId - ID of the plan to change to
   * @param {Object} options - Additional options (proration_behavior, effective_date)
   * @returns {Promise} Promise object representing the API response with plan comparison
   */
  previewPlanChange: async (currentSubscriptionId, newPlanId, options = {}) => 
    api.post('subscriptions/subscriptions/preview_plan_change/', {
      subscription_id: currentSubscriptionId,
      plan_id: newPlanId,
      ...options
    }),

  /**
   * Change subscription plan (upgrade or downgrade)
   * @param {string} subscriptionId - Subscription ID
   * @param {string} newPlanId - ID of the plan to change to
   * @param {Object} options - Additional options (proration_behavior, effective_date, trial_period_days)
   * @returns {Promise} Promise object representing the API response
   */
  changePlan: async (subscriptionId, newPlanId, options = {}) => 
    api.post(`subscriptions/subscriptions/${subscriptionId}/change_plan/`, {
      plan_id: newPlanId,
      ...options
    }),

  /**
   * Cancel a scheduled plan change
   * @param {string} subscriptionId - Subscription ID
   * @returns {Promise} Promise object representing the API response
   */
  cancelScheduledChange: async (subscriptionId) => 
    api.post(`subscriptions/subscriptions/${subscriptionId}/cancel_scheduled_change/`)
};

export default subscriptionAPI;