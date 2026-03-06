import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { authAPI } from '../utils/api';

const EmailVerification = () => {
  const { uidb64, token } = useParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState('verifying');
  const [message, setMessage] = useState('Verifying your email address...');

  useEffect(() => {
    const verifyEmail = async () => {
      try {
        const response = await authAPI.verifyEmail(uidb64, token);
        if (response.data.success) {
          setStatus('success');
          setMessage(response.data.message || 'Email verification successful. You can now log in.');
        } else {
          setStatus('error');
          setMessage(response.data.message || 'Email verification failed. Please try again or contact support.');
        }
      } catch (error) {
        setStatus('error');
        setMessage(
          error.response?.data?.message || 
          'Email verification failed. Please try again or contact support.'
        );
        console.error('Email verification error:', error);
      }
    };

    if (uidb64 && token) {
      verifyEmail();
    } else {
      setStatus('error');
      setMessage('Invalid verification link. Please check your email and try again.');
    }
  }, [uidb64, token]);

  const handleLogin = () => {
    navigate('/login');
  };

  const handleResend = async () => {
    setStatus('verifying');
    setMessage('Sending verification email...');

    // Show email input dialog
    const email = prompt('Please enter your email address:');

    if (!email) {
      setStatus('info');
      setMessage('Email is required to resend verification link.');
      return;
    }

    try {
      const response = await authAPI.resendVerificationEmail(email);
      if (response.data.success) {
        setStatus('info');
        setMessage(response.data.message || 'Verification email has been resent. Please check your inbox.');
      } else {
        setStatus('error');
        setMessage(response.data.message || 'Failed to resend verification email. Please try again or contact support.');
      }
    } catch (error) {
      setStatus('error');
      setMessage(
        error.response?.data?.message || 
        'Failed to resend verification email. Please try again or contact support.'
      );
      console.error('Resend verification email error:', error);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-[70vh] px-4">
      <div className="w-full max-w-md p-8 space-y-6 bg-white rounded-lg shadow-md">
        <h1 className="text-2xl font-bold text-center text-gray-800">Email Verification</h1>

        {status === 'verifying' && (
          <div className="flex flex-col items-center space-y-4">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
            <p className="text-center text-gray-600">{message}</p>
          </div>
        )}

        {status === 'success' && (
          <div className="space-y-4">
            <div className="flex justify-center">
              <svg className="w-16 h-16 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="https://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7"></path>
              </svg>
            </div>
            <p className="text-center text-gray-600">{message}</p>
            <div className="flex justify-center pt-4">
              <button
                onClick={handleLogin}
                className="px-4 py-2 text-white bg-blue-500 rounded hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
              >
                Go to Login
              </button>
            </div>
          </div>
        )}

        {status === 'error' && (
          <div className="space-y-4">
            <div className="flex justify-center">
              <svg className="w-16 h-16 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="https://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12"></path>
              </svg>
            </div>
            <p className="text-center text-gray-600">{message}</p>
            <div className="flex justify-center space-x-4 pt-4">
              <button
                onClick={handleResend}
                className="px-4 py-2 text-white bg-gray-500 rounded hover:bg-gray-600 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-opacity-50"
              >
                Resend Email
              </button>
              <button
                onClick={handleLogin}
                className="px-4 py-2 text-white bg-blue-500 rounded hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
              >
                Go to Login
              </button>
            </div>
          </div>
        )}

        {status === 'info' && (
          <div className="space-y-4">
            <div className="flex justify-center">
              <svg className="w-16 h-16 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="https://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
            </div>
            <p className="text-center text-gray-600">{message}</p>
            <div className="flex justify-center pt-4">
              <button
                onClick={handleLogin}
                className="px-4 py-2 text-white bg-blue-500 rounded hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50"
              >
                Go to Login
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default EmailVerification;
