import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import subscriptionAPI from '../services/subscriptionAPI';

const PaymentPage = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [selectedPlan, setSelectedPlan] = useState('monthly');

  const { currentUser } = useAuth();
  const { showNotification } = useNotification();
  const navigate = useNavigate();

  useEffect(() => {
    if (!currentUser) navigate('/login');
  }, [currentUser, navigate]);

  const handleStripeCheckout = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await subscriptionAPI.createCheckout(selectedPlan);
      const sessionUrl = response.data.url;
      window.location.href = sessionUrl; // Stripe hosted payment page
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to initiate payment.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen mt-5 bg-gray-100 pt-28 px-4 sm:px-6 lg:px-8">
      <div className="max-w-2xl pt-5 mx-auto">
        <h2 className="text-3xl font-extrabold text-gray-900 mb-6 text-center">
          Subscription Checkout
        </h2>

        {error && (
          <div className="mb-6 bg-red-100 text-red-800 px-4 py-3 rounded">
            {error}
          </div>
        )}

        <div className="mb-6">
          <label className="block text-lg font-medium text-gray-700 mb-2">
            Choose a Plan:
          </label>
          <select
            value={selectedPlan}
            onChange={(e) => setSelectedPlan(e.target.value)}
            className="block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:ring-indigo-500 focus:border-indigo-500"
          >
            <option value="monthly">Monthly - ₹499</option>
            <option value="weekly">Weekly - ₹149</option>
            <option value="yearly">Yearly - ₹4999</option>
          </select>
        </div>

        <button
          onClick={handleStripeCheckout}
          disabled={loading}
          className="w-full bg-indigo-600 text-white py-3 px-6 rounded-md text-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          {loading ? 'Redirecting to Checkout...' : 'Proceed to Stripe Checkout'}
        </button>
      </div>
    </div>
  );
};

export default PaymentPage;