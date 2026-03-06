import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import subscriptionAPI from '../services/subscriptionAPI';

const CheckoutPage = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [plan, setPlan] = useState(null);
  const [coupon, setCoupon] = useState(null);
  const [couponCode, setCouponCode] = useState('');
  const [couponError, setCouponError] = useState('');
  const [validatingCoupon, setValidatingCoupon] = useState(false);
  const [paymentMethods, setPaymentMethods] = useState([]);
  const [selectedPaymentMethod, setSelectedPaymentMethod] = useState(null);
  const [paymentType, setPaymentType] = useState('saved'); // 'saved' or 'new'
  const [processingPayment, setProcessingPayment] = useState(false);
  const [securityInfo, setSecurityInfo] = useState(false);

  const { currentUser } = useAuth();
  const { showNotification } = useNotification();
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (!currentUser) {
      navigate('/login', { state: { from: '/checkout' } });
      return;
    }

    // Get query parameters
    const queryParams = new URLSearchParams(location.search);
    const planId = queryParams.get('plan_id');
    const couponCode = queryParams.get('coupon_code');

    if (!planId) {
      navigate('/subscription');
      return;
    }

    const fetchData = async () => {
      try {
        setLoading(true);

        // Fetch plan details
        const planResponse = await subscriptionAPI.getPlan(planId);
        setPlan(planResponse.data);

        // Fetch saved payment methods
        const methodsResponse = await subscriptionAPI.getPaymentMethods();
        setPaymentMethods(methodsResponse.data);

        // If there's a default payment method, select it
        const defaultMethod = methodsResponse.data.find(method => method.is_default);
        if (defaultMethod) {
          setSelectedPaymentMethod(defaultMethod.id);
        } else if (methodsResponse.data.length > 0) {
          setSelectedPaymentMethod(methodsResponse.data[0].id);
        }

        // If coupon code is provided, validate it
        if (couponCode) {
          try {
            const couponResponse = await subscriptionAPI.validateCoupon(couponCode, planId);
            setCoupon(couponResponse.data);
          } catch (err) {
            // If coupon validation fails, we'll still continue without it
            console.error('Coupon validation failed:', err);
          }
        }

        setLoading(false);
      } catch (err) {
        setError('Failed to load checkout information');
        setLoading(false);
      }
    };

    fetchData();
  }, [currentUser, navigate, location.search]);

  const handlePaymentMethodChange = (e) => {
    setSelectedPaymentMethod(e.target.value);
  };

  const handlePaymentTypeChange = (type) => {
    setPaymentType(type);
    if (type === 'saved' && paymentMethods.length > 0) {
      setSelectedPaymentMethod(paymentMethods[0].id);
    } else {
      setSelectedPaymentMethod(null);
    }
  };

  const handleCheckout = async () => {
    if (!plan) return;

    try {
      setProcessingPayment(true);

      // Create checkout session with selected payment method
      const response = await subscriptionAPI.createCheckout({
        plan_id: plan.id,
        coupon_code: coupon?.code,
        payment_method_id: selectedPaymentMethod,
        success_url: `${window.location.origin}/dashboard?subscription=success`,
        cancel_url: `${window.location.origin}/subscription?subscription=canceled`,
      });

      // Redirect to Stripe checkout or handle the response
      if (response.data.checkout_url) {
        window.location.href = response.data.checkout_url;
      } else {
        // Handle direct checkout completion
        showNotification('Subscription created successfully!', 'success');
        navigate('/dashboard?subscription=success');
      }
    } catch (err) {
      setProcessingPayment(false);
      if (err.response?.data?.error) {
        setError(err.response.data.error);
      } else {
        setError('Failed to process payment');
      }
    }
  };

  const toggleSecurityInfo = () => {
    setSecurityInfo(!securityInfo);
  };

  const validateCoupon = async () => {
    if (!couponCode) {
      setCouponError('Please enter a coupon code');
      return;
    }

    if (!plan) {
      setCouponError('Please select a plan first');
      return;
    }

    try {
      setValidatingCoupon(true);
      setCouponError('');

      const response = await subscriptionAPI.validateCoupon(couponCode, plan.id);
      setCoupon(response.data);
      setCouponError('');
    } catch (err) {
      setCoupon(null);
      if (err.response?.data?.error) {
        setCouponError(err.response.data.error);
      } else {
        setCouponError('Invalid coupon code');
      }
    } finally {
      setValidatingCoupon(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="spinner" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-extrabold text-gray-900 sm:text-4xl">
            Secure Checkout
          </h2>
          <p className="mt-4 text-xl text-gray-600">
            Complete your subscription purchase securely
          </p>
        </div>

        {error && (
          <div className="mb-8 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative">
            {error}
          </div>
        )}

        <div className="bg-white shadow overflow-hidden sm:rounded-lg">
          {/* Security Badge Section */}
          <div className="px-4 py-5 border-b border-gray-200 sm:px-6 bg-gray-50">
            <div className="flex items-center justify-between">
              <h3 className="text-lg leading-6 font-medium text-gray-900">
                Secure Transaction
              </h3>
              <div className="flex items-center space-x-4">
                <div className="flex items-center">
                  <svg className="h-5 w-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                  </svg>
                  <span className="ml-1 text-sm text-gray-600">SSL Encrypted</span>
                </div>
                <img src="https://cdn.shopify.com/s/files/1/0046/1574/9230/files/stripe-badge-white.png" alt="Powered by Stripe" className="h-6" />
                <button 
                  onClick={toggleSecurityInfo}
                  className="text-sm text-indigo-600 hover:text-indigo-500"
                >
                  {securityInfo ? 'Hide Details' : 'Security Details'}
                </button>
              </div>
            </div>

            {securityInfo && (
              <div className="mt-4 text-sm text-gray-600 bg-gray-100 p-4 rounded-md">
                <p className="font-medium mb-2">Your payment is secure:</p>
                <ul className="list-disc pl-5 space-y-1">
                  <li>All transactions are SSL encrypted and secure</li>
                  <li>We use Stripe, a PCI-DSS Level 1 compliant payment processor</li>
                  <li>Your card details are never stored on our servers</li>
                  <li>We employ industry-standard security measures to protect your data</li>
                  <li>All sensitive information is encrypted during transmission</li>
                </ul>
              </div>
            )}
          </div>

          {/* Order Summary Section */}
          <div className="px-4 py-5 sm:px-6">
            <h3 className="text-lg leading-6 font-medium text-gray-900">
              Order Summary
            </h3>
            {plan && (
              <div className="mt-4 border-t border-gray-200 pt-4">
                <div className="flex justify-between items-center">
                  <div>
                    <p className="text-lg font-medium text-gray-900">{plan.name} Plan</p>
                    <p className="text-sm text-gray-500">{plan.description}</p>
                    <p className="text-sm text-gray-500">Billing: {plan.billing_cycle}</p>
                  </div>
                  <div className="text-right">
                    {coupon && coupon.discounted_price ? (
                      <>
                        <p className="text-lg font-medium text-gray-900">${coupon.discounted_price}</p>
                        <p className="text-sm line-through text-gray-500">${plan.price}</p>
                        <p className="text-sm text-green-600">Save ${coupon.discount_amount}</p>
                      </>
                    ) : (
                      <p className="text-lg font-medium text-gray-900">${plan.price}</p>
                    )}
                  </div>
                </div>

                {coupon && (
                  <div className="mt-4 bg-green-50 border border-green-200 rounded-md p-3">
                    <div className="flex items-center">
                      <svg className="h-5 w-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                      </svg>
                      <p className="ml-2 text-sm font-medium text-green-800">
                        Coupon "{coupon.code}" applied
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Coupon Section */}
          <div className="px-4 py-5 sm:px-6 border-t border-gray-200">
            <h3 className="text-lg leading-6 font-medium text-gray-900 mb-4">
              Have a coupon?
            </h3>
            {!coupon ? (
              <div className="flex items-center space-x-2">
                <div className="flex-grow">
                  <input
                    type="text"
                    value={couponCode}
                    onChange={(e) => {
                      setCouponCode(e.target.value);
                      setCouponError('');
                    }}
                    placeholder="Enter coupon code"
                    className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
                  />
                </div>
                <button
                  type="button"
                  onClick={validateCoupon}
                  disabled={validatingCoupon || !couponCode}
                  className={`inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 ${
                    validatingCoupon || !couponCode ? 'opacity-50 cursor-not-allowed' : ''
                  }`}
                >
                  {validatingCoupon ? 'Validating...' : 'Apply'}
                </button>
              </div>
            ) : (
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <svg className="h-5 w-5 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <p className="ml-2 text-sm font-medium text-green-800">
                    Coupon "{coupon.code}" applied
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setCoupon(null);
                    setCouponCode('');
                    setCouponError('');
                  }}
                  className="text-sm text-red-600 hover:text-red-500"
                >
                  Remove
                </button>
              </div>
            )}
            {couponError && (
              <p className="mt-2 text-sm text-red-600">{couponError}</p>
            )}
          </div>

          {/* Payment Method Section */}
          <div className="px-4 py-5 sm:px-6 border-t border-gray-200">
            <h3 className="text-lg leading-6 font-medium text-gray-900 mb-4">
              Payment Method
            </h3>

            <div className="flex space-x-4 mb-6">
              <button
                type="button"
                onClick={() => handlePaymentTypeChange('saved')}
                className={`px-4 py-2 text-sm font-medium rounded-md ${
                  paymentType === 'saved'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-white text-gray-700 border border-gray-300'
                }`}
              >
                Saved Payment Methods
              </button>
              <button
                type="button"
                onClick={() => handlePaymentTypeChange('new')}
                className={`px-4 py-2 text-sm font-medium rounded-md ${
                  paymentType === 'new'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-white text-gray-700 border border-gray-300'
                }`}
              >
                Pay with New Method
              </button>
            </div>

            {paymentType === 'saved' ? (
              <div>
                {paymentMethods.length > 0 ? (
                  <div className="space-y-4">
                    {paymentMethods.map((method) => (
                      <label key={method.id} className="flex items-center p-4 border rounded-md cursor-pointer hover:bg-gray-50">
                        <input
                          type="radio"
                          name="paymentMethod"
                          value={method.id}
                          checked={selectedPaymentMethod === method.id}
                          onChange={handlePaymentMethodChange}
                          className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                        />
                        <div className="ml-3 flex items-center">
                          {method.brand === 'visa' && (
                            <svg className="h-8 w-8 mr-2" viewBox="0 0 32 32" fill="none">
                              <rect x="0" y="0" width="32" height="32" rx="4" fill="#1A1F71" />
                              <path d="M13.3 13.5H10L8 19.5H11.3L13.3 13.5Z" fill="white" />
                              <path d="M19.5 13.7C18.8 13.5 18 13.3 17.3 13.3C15.3 13.3 13.8 14.4 13.8 16C13.8 17.2 14.8 17.8 15.6 18.2C16.4 18.6 16.6 18.9 16.6 19.2C16.6 19.7 16 19.9 15.4 19.9C14.6 19.9 13.8 19.7 13.1 19.4L12.8 19.3L12.5 21.8C13.3 22.1 14.6 22.3 15.9 22.3C18.1 22.3 19.5 21.2 19.5 19.5C19.5 18.5 18.9 17.8 17.7 17.2C17 16.8 16.5 16.6 16.5 16.2C16.5 15.9 16.8 15.6 17.5 15.6C18.1 15.6 18.6 15.7 19 15.9L19.2 16L19.5 13.7Z" fill="white" />
                              <path d="M24 13.5H22.1C21.5 13.5 21.1 13.7 20.9 14.3L18 22H20.3C20.3 22 20.6 21.1 20.7 20.8C21 20.8 23.1 20.8 23.5 20.8C23.6 21.2 23.8 22 23.8 22H25.8L24 13.5ZM21.3 18.8C21.5 18.3 22.2 16.3 22.2 16.3C22.2 16.3 22.4 15.8 22.5 15.5L22.6 16.2C22.6 16.2 23 18.4 23.1 18.8H21.3Z" fill="white" />
                            </svg>
                          )}
                          {method.brand === 'mastercard' && (
                            <svg className="h-8 w-8 mr-2" viewBox="0 0 32 32" fill="none">
                              <rect x="0" y="0" width="32" height="32" rx="4" fill="#EB001B" />
                              <circle cx="12" cy="16" r="6" fill="#EB001B" />
                              <circle cx="20" cy="16" r="6" fill="#F79E1B" />
                              <path d="M16 20.5C18.5 18.5 18.5 13.5 16 11.5C13.5 13.5 13.5 18.5 16 20.5Z" fill="#FF5F00" />
                            </svg>
                          )}
                          {method.brand === 'amex' && (
                            <svg className="h-8 w-8 mr-2" viewBox="0 0 32 32" fill="none">
                              <rect x="0" y="0" width="32" height="32" rx="4" fill="#006FCF" />
                              <path d="M16.3 17.9H19.5L20.5 16.5L21.5 17.9H27V19.2C26.8 20.5 25.7 21.5 24.3 21.5H16.3V17.9Z" fill="white" />
                              <path d="M26.4 16.5H24.3L21.5 12.1H16.8C15.5 12.1 14.4 13.1 14.2 14.4V17.9H19.5L20.5 16.5L21.5 17.9H27V16.5H26.4Z" fill="white" />
                              <path d="M14.2 14.4C14.4 13.1 15.5 12.1 16.8 12.1H21.5L24.3 16.5H26.4L23.1 11.5C22.7 11 22 10.5 21.2 10.5H14.8C12.7 10.5 11 12.2 11 14.3V21.5H14.2V14.4Z" fill="white" />
                            </svg>
                          )}
                          <div>
                            <p className="text-sm font-medium text-gray-900">
                              {method.brand.charAt(0).toUpperCase() + method.brand.slice(1)} •••• {method.last4}
                            </p>
                            <p className="text-xs text-gray-500">
                              Expires {method.exp_month}/{method.exp_year}
                              {method.is_default && (
                                <span className="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                  Default
                                </span>
                              )}
                            </p>
                          </div>
                        </div>
                      </label>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-4 text-gray-500">
                    <p>No saved payment methods found.</p>
                    <button
                      type="button"
                      onClick={() => handlePaymentTypeChange('new')}
                      className="mt-2 text-indigo-600 hover:text-indigo-500"
                    >
                      Add a new payment method
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-y-6 sm:grid-cols-2 sm:gap-x-4">
                <div className="sm:col-span-2 mb-4">
                  <p className="text-sm text-gray-700 mb-2">Select Payment Method:</p>
                  <div className="flex space-x-4">
                    <div className="flex items-center">
                      <input
                        id="card"
                        name="payment-type"
                        type="radio"
                        checked={true}
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                      />
                      <label htmlFor="card" className="ml-2 block text-sm text-gray-700">
                        Credit Card
                      </label>
                    </div>
                    <div className="flex items-center">
                      <input
                        id="paypal"
                        name="payment-type"
                        type="radio"
                        disabled
                        className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300"
                      />
                      <label htmlFor="paypal" className="ml-2 block text-sm text-gray-700">
                        PayPal (Coming Soon)
                      </label>
                    </div>
                  </div>
                </div>

                <div className="sm:col-span-2">
                  <div className="flex justify-between">
                    <label htmlFor="card-number" className="block text-sm font-medium text-gray-700">
                      Card Number
                    </label>
                    <div className="flex items-center">
                      <img src="https://www.paypalobjects.com/webstatic/mktg/logo/AM_mc_vs_dc_ae.jpg" alt="Accepted Cards" className="h-5" />
                    </div>
                  </div>
                  <div className="mt-1">
                    <input
                      type="text"
                      name="card-number"
                      id="card-number"
                      placeholder="1234 5678 9012 3456"
                      className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
                    />
                  </div>
                </div>

                <div>
                  <label htmlFor="expiration-date" className="block text-sm font-medium text-gray-700">
                    Expiration Date (MM/YY)
                  </label>
                  <div className="mt-1">
                    <input
                      type="text"
                      name="expiration-date"
                      id="expiration-date"
                      placeholder="MM/YY"
                      className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
                    />
                  </div>
                </div>

                <div>
                  <label htmlFor="cvc" className="block text-sm font-medium text-gray-700">
                    CVC
                  </label>
                  <div className="mt-1">
                    <input
                      type="text"
                      name="cvc"
                      id="cvc"
                      placeholder="123"
                      className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
                    />
                  </div>
                </div>

                <div className="sm:col-span-2">
                  <label htmlFor="name-on-card" className="block text-sm font-medium text-gray-700">
                    Name on Card
                  </label>
                  <div className="mt-1">
                    <input
                      type="text"
                      name="name-on-card"
                      id="name-on-card"
                      placeholder="John Doe"
                      className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
                    />
                  </div>
                </div>

                <div className="sm:col-span-2 flex items-center">
                  <input
                    id="save-card"
                    name="save-card"
                    type="checkbox"
                    className="h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded"
                  />
                  <label htmlFor="save-card" className="ml-2 block text-sm text-gray-700">
                    Save this card for future payments
                  </label>
                </div>
              </div>
            )}
          </div>

          {/* Checkout Button Section */}
          <div className="px-4 py-5 sm:px-6 border-t border-gray-200 bg-gray-50">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">
                  By completing this purchase, you agree to our{' '}
                  <a href="/terms" className="text-indigo-600 hover:text-indigo-500">
                    Terms of Service
                  </a>{' '}
                  and{' '}
                  <a href="/privacy" className="text-indigo-600 hover:text-indigo-500">
                    Privacy Policy
                  </a>
                </p>
              </div>
              <button
                type="button"
                onClick={handleCheckout}
                disabled={processingPayment || (paymentType === 'saved' && !selectedPaymentMethod)}
                className={`inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 ${
                  processingPayment || (paymentType === 'saved' && !selectedPaymentMethod)
                    ? 'opacity-50 cursor-not-allowed'
                    : ''
                }`}
              >
                {processingPayment ? (
                  <>
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing...
                  </>
                ) : (
                  <>
                    <svg className="mr-2 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                    </svg>
                    Complete Secure Purchase
                  </>
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Trust Badges Section */}
        <div className="mt-8 text-center">
          <p className="text-sm font-medium text-gray-700 mb-4">Trusted By</p>
          <div className="flex justify-center space-x-8">
            <img src="https://cdn.shopify.com/s/files/1/0046/1574/9230/files/stripe-badge-white.png" alt="Stripe" className="h-8" />
            <img src="https://cdn.shopify.com/s/files/1/0046/1574/9230/files/norton-secured-seal.png" alt="Norton Secured" className="h-8" />
            <img src="https://cdn.shopify.com/s/files/1/0046/1574/9230/files/ssl-secure-badge.png" alt="SSL Secure" className="h-8" />
            <img src="https://cdn.shopify.com/s/files/1/0046/1574/9230/files/mcafee-secure-badge.png" alt="McAfee Secure" className="h-8" />
          </div>
        </div>
      </div>
    </div>
  );
};

export default CheckoutPage;
