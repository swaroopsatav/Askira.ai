import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

function Register() {
  const [form, setForm] = useState({
    fullname: '',
    email: '',
    password: '',
    cpassword: '',
    terms: false,
  });
  const [errors, setErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);
  const [showCPassword, setShowCPassword] = useState(false);
  const [success, setSuccess] = useState('');
  const { register, loading, error } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm({ ...form, [name]: type === 'checkbox' ? checked : value });
    setErrors({ ...errors, [name]: '' });
  };

  const validate = () => {
    let valid = true;
    let newErrors = {};
    if (!form.fullname.trim()) {
      newErrors.fullname = 'Full name is required.';
      valid = false;
    }
    const emailPattern = /^\S+@\S+\.\S+$/;
    if (!form.email.trim()) {
      newErrors.email = 'Email is required.';
      valid = false;
    } else if (!emailPattern.test(form.email.trim())) {
      newErrors.email = 'Please enter a valid email address.';
      valid = false;
    }
    if (!form.password.trim()) {
      newErrors.password = 'Password is required.';
      valid = false;
    } else if (form.password.length < 6) {
      newErrors.password = 'Password must be at least 6 characters.';
      valid = false;
    }
    if (!form.cpassword.trim()) {
      newErrors.cpassword = 'Please confirm your password.';
      valid = false;
    } else if (form.cpassword !== form.password) {
      newErrors.cpassword = 'Passwords do not match.';
      valid = false;
    }
    if (!form.terms) {
      newErrors.terms = 'You must agree to the Terms and Conditions.';
      valid = false;
    }
    setErrors(newErrors);
    return valid;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (validate()) {
      try {
        await register({
          username: form.email, // use email as username
          email: form.email,
          password: form.password,
          firstname: form.fullname,
          terms_accepted: true,
          privacy_accepted: true,
        });
        setSuccess('Registration successful! Please check your email to verify your account.');
        setTimeout(() => {
          navigate('/login');
        }, 2000);
      } catch (err) {
        // error handled by AuthContext
      }
    }
  };

  return (
    <main id="pagemain">
      <section id="loginsection">
        <div className="container pt-5 pb-5">
          <div className="login-forms ps-4 pe-4 ps-md-0 pe-md-0">
            <div className="form-insides ms-auto me-auto pt-5 pb-5">
              <h2 className="text-center mb-5">Sign Up</h2>
              {success && <div className="alert alert-success text-center mb-4">{success}</div>}
              <form id="loginForm" noValidate onSubmit={handleSubmit}>
                {/* Name Field */}
                <div className="mb-4 position-relative">
                  <img src="/img/user.png" className="icon-main position-absolute" alt="User" />
                  <input
                    type="text"
                    id="fullname"
                    name="fullname"
                    placeholder="Fullname"
                    className={`form-control${errors.fullname ? ' is-invalid' : ''}`}
                    value={form.fullname}
                    onChange={handleChange}
                    required
                  />
                  <div id="nameError" className="invalid-feedback">{errors.fullname}</div>
                </div>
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
                {/* Confirm Password Field */}
                <div className="mb-4 position-relative">
                  <img src="/img/password.png" className="icon-main position-absolute" alt="Password" />
                  <input
                    type={showCPassword ? 'text' : 'password'}
                    id="cpassword"
                    name="cpassword"
                    placeholder="Confirm Password"
                    className={`form-control${errors.cpassword ? ' is-invalid' : ''}`}
                    value={form.cpassword}
                    onChange={handleChange}
                    required
                  />
                  <img
                    src="/img/eye.png"
                    className="icon-eye position-absolute"
                    alt="Show Confirm Password"
                    style={{ cursor: 'pointer' }}
                    onClick={() => setShowCPassword((v) => !v)}
                  />
                  <div id="cpasswordError" className="invalid-feedback">{errors.cpassword}</div>
                </div>
                <div className="mb-4">
                  <label className="text-muted">
                    <input
                      type="checkbox"
                      className="me-2"
                      name="terms"
                      checked={form.terms}
                      onChange={handleChange}
                    />
                    I agree to the Askira.ai <a href="#" className="text-dark">Terms and Conditions</a>
                  </label>
                  {errors.terms && <div className="invalid-feedback d-block">{errors.terms}</div>}
                </div>
                {/* Submit Button */}
                <div className="mb-4">
                  <button type="submit" className="btn btn-gradient w-100 mw-100" disabled={loading}>
                    {loading ? 'Signing Up...' : 'Sign Up'}
                  </button>
                </div>
                {error && <div className="text-danger text-center mb-4">{error}</div>}
              </form>
              <div className="mb-4 text-center">Already have an account? <Link to="/login" className="text-primary">Sign In</Link></div>
              <div className="mb-4 text-center">OR</div>
              <div className="mb-4 text-center">
                <button type="button" className="btn btn-outline-secondary w-100 mw-100 d-flex gap-3 align-items-center justify-content-center">
                  <img src="/img/google-ico.png" alt="Google" />Continue with Google
                </button>
              </div>
              <div className="mb-0 text-center">
                <button type="button" className="btn btn-outline-secondary w-100 mw-100 d-flex gap-3 align-items-center justify-content-center">
                  <img src="/img/fb-ico.png" alt="Facebook" />Continue with Facebook
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

export default Register;
