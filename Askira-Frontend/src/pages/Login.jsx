import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useGoogleLogin } from '@react-oauth/google';
import { ensureCSRFToken } from '../utils/csrf';

function Login() {
  const [form, setForm] = useState({
    email: '',
    password: '',
  });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const { login, loading, error, googleLogin } = useAuth();
  const navigate = useNavigate();
  const [socialLoading, setSocialLoading] = useState({ google: false });
  
  // Check for session expired parameter and ensure CSRF token
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const sessionExpired = params.get('session_expired');
    
    if (sessionExpired) {
      setErrors(prev => ({
        ...prev,
        session: 'Your session has expired. Please log in again.'
      }));
      
      // Clean up the URL
      const cleanUrl = window.location.pathname;
      window.history.replaceState({}, document.title, cleanUrl);
    }
    
    // Ensure we have a CSRF token
    const getCSRFToken = async () => {
      try {
        await ensureCSRFToken();
      } catch (err) {
        console.error('Failed to get CSRF token:', err);
      }
    };
    
    getCSRFToken();
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm({ ...form, [name]: value });
    setErrors({ ...errors, [name]: '' });
  };

  const validate = () => {
    let isValid = true;
    let newErrors = {};
    const emailVal = form.email.trim();
    if (!emailVal) {
      newErrors.email = 'Email is required.';
      isValid = false;
    } else if (!/^\S+@\S+\.\S+$/.test(emailVal)) {
      newErrors.email = 'Enter a valid email address.';
      isValid = false;
    }
    const passVal = form.password.trim();
    if (!passVal) {
      newErrors.password = 'Password is required.';
      isValid = false;
    } else if (passVal.length < 6) {
      newErrors.password = 'Password must be at least 6 characters.';
      isValid = false;
    }
    setErrors(newErrors);
    return isValid;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (validate()) {
      try {
        // Ensure we have a fresh CSRF token before login
        await ensureCSRFToken();
        
        const response = await login({ username: form.email, password: form.password });
        console.log(response);
        navigate('/dashboard');
      } catch (err) {
        // error is handled by AuthContext
      }
    }
  };

  // Google login handler
  const handleGoogleLogin = useGoogleLogin({
    onSuccess: async (tokenResponse) => {
      setSocialLoading((l) => ({ ...l, google: true }));
      try {
        await googleLogin(tokenResponse.access_token);
        navigate('/dashboard');
      } catch (err) {
        // error handled by AuthContext
      } finally {
        setSocialLoading((l) => ({ ...l, google: false }));
      }
    },
    onError: () => {
      setSocialLoading((l) => ({ ...l, google: false }));
    },
    flow: 'implicit',
  });

  return (
    <main id="pagemain">
      <section id="loginsection">
        <div className="container pt-5 pb-5">
          <div className="login-forms ps-4 pe-4 ps-md-0 pe-md-0">
            <div className="form-insides ms-auto me-auto pt-5 pb-5">
              <h2 className="text-center mb-5">Sign In</h2>
              
              {errors.session && (
                <div className="alert alert-warning text-center">
                  {errors.session}
                </div>
              )}
              {error && !errors.session && (
                <div className="alert alert-danger text-center">
                  {error}
                </div>
              )}
              
              <form id="loginForm" noValidate onSubmit={handleSubmit}>
                {/* Email Field */}
                <div className="mb-4 position-relative">
                  <img src="/img/email.png" className="icon-main position-absolute" alt="Email" />
                  <input
                    type="email"
                    id="email"
                    name="email"
                    placeholder="Email"
                    className={`form-control${errors.email ? ' is-invalid' : ''}`}
                    value={form.email}
                    onChange={handleChange}
                    required
                  />
                  <div id="emailError" className="invalid-feedback">{errors.email}</div>
                </div>
                
                {/* Password Field */}
                <div className="mb-4 position-relative">
                  <img src="/img/password.png" className="icon-main position-absolute" alt="Password" />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    id="password"
                    name="password"
                    placeholder="Password"
                    className={`form-control${errors.password ? ' is-invalid' : ''}`}
                    value={form.password}
                    onChange={handleChange}
                    required
                  />
                  <img
                    src="/img/eye.png"
                    className="icon-eye position-absolute"
                    alt="Show Password"
                    style={{ cursor: 'pointer' }}
                    onClick={() => setShowPassword((v) => !v)}
                  />
                  <div id="passwordError" className="invalid-feedback">{errors.password}</div>
                </div>
                
                <div className="mb-4 d-flex justify-content-between">
                  <div className="form-check">
                    <input type="checkbox" className="form-check-input" id="rememberMe" />
                    <label className="form-check-label" htmlFor="rememberMe">Remember me</label>
                  </div>
                  <Link to="/forgot-password" className="text-primary text-decoration-none">
                    Forgot Password?
                  </Link>
                </div>

                {/* Login Button */}
                <button 
                  type="submit" 
                  className="btn btn-primary w-100 mb-3"
                  disabled={loading}
                >
                  {loading ? 'Signing in...' : 'Sign In'}
                </button>

                <div className="text-center mb-3">
                  <span className="text-muted">Or continue with</span>
                </div>

                {/* Social Login Buttons */}
                <div className="d-flex flex-column gap-3">
                  <button 
                    type="button" 
                    className="btn btn-outline-primary w-100 d-flex align-items-center justify-content-center gap-2"
                    onClick={handleGoogleLogin}
                    disabled={socialLoading.google || loading}
                  >
                    <img 
                      src="/img/google-ico.png" 
                      alt="Google" 
                      style={{ width: '20px', height: '20px' }} 
                    />
                    Continue with Google
                    {socialLoading.google && (
                      <span className="spinner-border spinner-border-sm ms-2" role="status" aria-hidden="true"></span>
                    )}
                  </button>
                  
                  <button 
                    type="button" 
                    className="btn btn-outline-secondary w-100 d-flex align-items-center justify-content-center gap-2"
                    disabled={loading}
                  >
                    <img 
                      src="/img/fb-ico.png" 
                      alt="Facebook" 
                      style={{ width: '20px', height: '20px' }} 
                    />
                    Continue with Facebook
                  </button>
                </div>

                <div className="text-center mt-4">
                  Don't have an account?{' '}
                  <Link to="/signup" className="text-primary text-decoration-none">
                    Sign up
                  </Link>
                </div>
              </form>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

export default Login;