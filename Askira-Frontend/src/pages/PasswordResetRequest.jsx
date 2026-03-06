import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import { authAPI } from '../utils/api';
import { validateForm } from '../utils/validation';

function PasswordResetRequest() {
  const [formData, setFormData] = useState({ email: '' });
  const [formErrors, setFormErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [isSuccess, setIsSuccess] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });

    if (formErrors[name]) {
      setFormErrors({ ...formErrors, [name]: '' });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');
    setIsSuccess(false);

    const fields = [{ name: 'email', type: 'email', required: true }];
    const { isValid, errors } = validateForm(formData, fields);

    if (!isValid) {
      setFormErrors(errors);
      setLoading(false);
      return;
    }

    try {
      const response = await authAPI.resetPassword(formData.email);
      if (response.data.success) {
        setIsSuccess(true);
        setMessage(
          response.data.message ||
            'Password reset email has been sent. Please check your inbox.'
        );
        setFormData({ email: '' });
      } else {
        setMessage(
          response.data.message || 'Failed to send password reset email. Please try again.'
        );
      }
    } catch (error) {
      const errorMessage =
        error.response?.data?.message ||
        'Failed to send password reset email. Please try again.';
      setMessage(errorMessage);
      if (error.response?.data?.errors) {
        setFormErrors(error.response.data.errors);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto py-8 px-4 max-w-md">
      <h2 className="text-2xl font-bold mb-6">Reset Password</h2>

      <div className="bg-white p-6 rounded shadow-md">
        {isSuccess ? (
          <div className="space-y-4">
            <div className="flex justify-center">
              <svg
                className="w-16 h-16 text-green-500"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="2"
                  d="M5 13l4 4L19 7"
                />
              </svg>
            </div>
            <p className="text-center text-gray-600">{message}</p>
            <div className="flex justify-center pt-4">
              <Link
                to="/login"
                className="px-4 py-2 text-white bg-blue-500 rounded hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
              >
                Back to Login
              </Link>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <p className="mb-4 text-gray-600">
              Enter your email address and we'll send you a link to reset your password.
            </p>

            <FormInput
              label="Email"
              name="email"
              type="email"
              value={formData.email}
              onChange={handleChange}
              error={formErrors.email}
              required
            />

            <div className="mt-6">
              <Button type="submit" loading={loading} className="w-full">
                Send Reset Link
              </Button>
            </div>

            {message && (
              <p className="mt-4 text-red-500">
                {message}
              </p>
            )}

            <div className="mt-4 text-center">
              <p>
                Remember your password?{' '}
                <Link to="/login" className="text-blue-500 hover:underline">
                  Login
                </Link>
              </p>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}

export default PasswordResetRequest;
