import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation, useParams, Link } from 'react-router-dom';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import { authAPI } from '../utils/api';
import { validateForm, validatePassword } from '../utils/validation';
import { FaEye, FaEyeSlash } from 'react-icons/fa';

function PasswordResetConfirm() {
  const navigate = useNavigate();
  const location = useLocation();
  const { uidb64, token } = useParams(); // Extract from path parameters
  const [formData, setFormData] = useState({
    new_password: '',
    confirm_password: '',
  });
  const [formErrors, setFormErrors] = useState({});
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [isSuccess, setIsSuccess] = useState(false);
  const [tokenData, setTokenData] = useState({
    uidb64: '',
    token: '',
  });

  // Set token data from path parameters
  useEffect(() => {
    if (!uidb64 || !token) {
      setMessage('Invalid password reset link. Please request a new one.');
      return;
    }

    setTokenData({ uidb64, token });
  }, [uidb64, token]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });

    // Clear error for this field when user types
    if (formErrors[name]) {
      setFormErrors({ ...formErrors, [name]: '' });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage('');
    setIsSuccess(false);

    // Validate form
    const fields = [
      { name: 'new_password', type: 'password', required: true },
      { name: 'confirm_password', required: true }
    ];

    const { isValid, errors } = validateForm(formData, fields);

    // Check if passwords match
    if (formData.new_password !== formData.confirm_password) {
      setFormErrors({
        ...errors,
        confirm_password: 'Passwords do not match'
      });
      setLoading(false);
      return;
    }

    // Validate password strength
    const passwordValidation = validatePassword(formData.new_password);
    if (!passwordValidation.isValid) {
      setFormErrors({
        ...errors,
        new_password: passwordValidation.errors
      });
      setLoading(false);
      return;
    }

    if (!isValid) {
      setFormErrors(errors);
      setLoading(false);
      return;
    }

    try {
      // Make sure we have the token data
      if (!tokenData.uidb64 || !tokenData.token) {
        setMessage('Invalid password reset link. Please request a new one.');
        setLoading(false);
        return;
      }

      const response = await authAPI.confirmResetPassword({
        uidb64: tokenData.uidb64,
        token: tokenData.token,
        password: formData.new_password
      });

      if (response.data.success) {
        setIsSuccess(true);
        setMessage(response.data.message || 'Your password has been reset successfully.');
        // Clear form
        setFormData({ new_password: '', confirm_password: '' });
      } else {
        setMessage(response.data.message || 'Failed to reset password. Please try again.');
      }
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Failed to reset password. Please try again.';
      setMessage(errorMessage);

      // Set form errors if they're returned from the API
      if (error.response?.data?.errors) {
        setFormErrors(error.response.data.errors);
      }
    } finally {
      setLoading(false);
    }
  };

  // Format password errors for display
  const formatPasswordErrors = (errors) => {
    if (!errors) return '';
    if (typeof errors === 'string') return errors;
    if (Array.isArray(errors)) return errors.join('. ');
    return errors;
  };

  return (
    <div className="container mx-auto py-8 px-4 max-w-md">
      <h2 className="text-2xl font-bold mb-6">Reset Password</h2>

      <div className="bg-white p-6 rounded shadow-md">
        {isSuccess ? (
          <div className="space-y-4">
            <div className="flex justify-center">
              <svg className="w-16 h-16 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7"></path>
              </svg>
            </div>
            <p className="text-center text-gray-600">{message}</p>
            <div className="flex justify-center pt-4">
              <Link to="/login" className="px-4 py-2 text-white bg-blue-500 rounded hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50">
                Go to Login
              </Link>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <p className="mb-4 text-gray-600">
              Enter your new password below.
            </p>

            <div className="mb-4">
              <label className="block text-gray-700 font-medium mb-1" htmlFor="new_password">
                New Password
              </label>
              <div className="relative">
                <input
                  type={showNewPassword ? 'text' : 'password'}
                  name="new_password"
                  id="new_password"
                  value={formData.new_password}
                  onChange={handleChange}
                  required
                  className={`w-full px-4 py-2 border rounded focus:outline-none focus:ring ${
                    formErrors.new_password ? 'border-red-500' : 'border-gray-300'
                  }`}
                />
                <button
                  type="button"
                  onClick={() => setShowNewPassword(!showNewPassword)}
                  className="absolute right-3 mt-3 text-black"
                >
                  {showNewPassword ? <FaEyeSlash /> : <FaEye />}
                </button>
              </div>
              {formErrors.new_password && (
                <div className="text-red-500 text-sm mt-1">{formatPasswordErrors(formErrors.new_password)}</div>
              )}
            </div>

            <div className="mb-4">
              <label className="block text-gray-700 font-medium mb-1" htmlFor="confirm_password">
                Confirm Password
              </label>
              <div className="relative">
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  name="confirm_password"
                  id="confirm_password"
                  value={formData.confirm_password}
                  onChange={handleChange}
                  required
                  className={`w-full px-4 py-2 border rounded focus:outline-none focus:ring ${
                    formErrors.confirm_password ? 'border-red-500' : 'border-gray-300'
                  }`}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute right-3 mt-3 text-black"
                >
                  {showConfirmPassword ? <FaEyeSlash /> : <FaEye />}
                </button>
              </div>
              {formErrors.confirm_password && (
                <div className="text-red-500 text-sm mt-1">{formErrors.confirm_password}</div>
              )}
            </div>

            <div className="mt-6">
              <Button 
                type="submit" 
                loading={loading} 
                className="w-full"
              >
                Reset Password
              </Button>
            </div>

            {message && (
              <p className="mt-4 text-red-500">
                {message}
              </p>
            )}
          </form>
        )}
      </div>
    </div>
  );
}

export default PasswordResetConfirm;
