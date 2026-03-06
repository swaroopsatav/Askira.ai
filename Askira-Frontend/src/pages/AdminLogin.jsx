import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Form, Button, InputGroup, Stack } from 'react-bootstrap';
import { validateForm } from '../utils/validation';
import { FaLock } from 'react-icons/fa';
import { FiEye, FiEyeOff } from 'react-icons/fi';
import { clearAuthTokens, getAuthToken, getRefreshToken } from '../utils/auth';
import './AdminLogin.css';

function AdminLogin() {
    const [formData, setFormData] = useState({ username: '', password: '', rememberMe: true });
    const [formErrors, setFormErrors] = useState({});
    const [showPassword, setShowPassword] = useState(false);
    const [loginError, setLoginError] = useState('');
    const { Adminlogin, loading } = useAuth();
    const navigate = useNavigate();

    // Check if already logged in
    useEffect(() => {
        const checkAuth = async () => {
            const token = getAuthToken();
            const refreshToken = getRefreshToken();
            const userRole = localStorage.getItem('user_role');
            
            // Clear any invalid token combinations
            if ((!token && refreshToken) || (token && !userRole)) {
                clearAuthTokens();
                localStorage.removeItem('user_role');
                return;
            }
            
            // If we have a token but no refresh token, it's invalid
            if (token && !refreshToken) {
                clearAuthTokens();
                localStorage.removeItem('user_role');
                return;
            }
            
            // Redirect based on user role
            if (token && userRole === 'admin') {
                navigate('/admin/dashboard');
            } else if (token) {
                navigate('/dashboard');
            }
        };
        
        checkAuth();
    }, [navigate]);

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;
        const val = type === 'checkbox' ? checked : value;
        setFormData({ ...formData, [name]: val });
        if (formErrors[name]) setFormErrors({ ...formErrors, [name]: '' });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoginError('');
        
        const fields = [
            { name: 'username', required: true },
            { name: 'password', required: true }
        ];
        
        const { isValid, errors } = validateForm(formData, fields);
        if (!isValid) return setFormErrors(errors);
        
        try {
            // Clear any existing auth state
            clearAuthTokens();
            localStorage.removeItem('user_role');
            
            try {
                const response = await Adminlogin({
                    username: formData.username.trim(),
                    password: formData.password,
                    rememberMe: formData.rememberMe
                });
                
                if (response && response.data) {
                    // Set user role in localStorage
                    localStorage.setItem('user_role', 'admin');
                    
                    // Redirect to admin dashboard
                    navigate('/admin/dashboard');
                    
                    // Force a page reload to ensure all auth state is properly initialized
                    // but only if we're not already on the dashboard
                    if (!window.location.pathname.includes('/admin/dashboard')) {
                        window.location.reload();
                    }
                } else {
                    setLoginError('Invalid response from server');
                }
            } catch (error) {
                console.error('Login error:', error);
                setLoginError(error.message || 'Login failed. Please try again.');
                
                // Clear any partial auth state
                clearAuthTokens();
                localStorage.removeItem('user_role');
            }
        } catch (error) {
            console.error('Login error:', error);
            setLoginError(error.message || 'Failed to login. Please try again.');
        }
    };

    const togglePasswordVisibility = () => {
        setShowPassword(!showPassword);
    };

    return (
        <div className="auth-main">
            <div className="auth-wrapper v1">
                <div className="auth-form">
                    <div className="position-relative">
                        <div className="auth-bg">
                            <span className="r"></span>
                            <span className="r s"></span>
                            <span className="r s"></span>
                            <span className="r"></span>
                        </div>
                        <div className="login-form">
                            <div className="text-center mb-4">
                                <h2 className="f-w-500">Admin Login</h2>
                            </div>
                            
                            <Form onSubmit={handleSubmit}>
                                <Form.Group className="mb-3" controlId="username">
                                    <Form.Control
                                        type="text"
                                        name="username"
                                        value={formData.username}
                                        onChange={handleChange}
                                        placeholder="Username"
                                        isInvalid={!!formErrors.username}
                                        className={formErrors.username ? 'is-invalid' : ''}
                                    />
                                    <Form.Control.Feedback type="invalid">
                                        {formErrors.username}
                                    </Form.Control.Feedback>
                                </Form.Group>

                                <Form.Group className="mb-3" controlId="password">
                                    <InputGroup>
                                        <Form.Control
                                            type={showPassword ? 'text' : 'password'}
                                            name="password"
                                            value={formData.password}
                                            onChange={handleChange}
                                            placeholder="Password"
                                            isInvalid={!!formErrors.password}
                                            className={formErrors.password ? 'is-invalid' : ''}
                                        />
                                        <Button 
                                            variant="outline-secondary" 
                                            onClick={togglePasswordVisibility}
                                            className="border-start-0"
                                        >
                                            {showPassword ? <FiEyeOff /> : <FiEye />}
                                        </Button>
                                        <Form.Control.Feedback type="invalid">
                                            {formErrors.password}
                                        </Form.Control.Feedback>
                                    </InputGroup>
                                </Form.Group>

                                <Stack direction="horizontal" className="mt-1 justify-content-between align-items-center mb-4">
                                    <Form.Group controlId="rememberMe">
                                        <Form.Check
                                            type="checkbox"
                                            label="Remember me?"
                                            name="rememberMe"
                                            checked={formData.rememberMe}
                                            onChange={handleChange}
                                            className="text-muted"
                                        />
                                    </Form.Group>
                                    <Link to="/forgot-password" className="text-secondary f-w-400">
                                        Forgot Password?
                                    </Link>
                                </Stack>

                                <div className="d-grid gap-2">
                                    <Button 
                                        type="submit" 
                                        variant="primary" 
                                        size="lg"
                                        disabled={loading}
                                    >
                                        {loading ? 'Logging in...' : 'Login'}
                                    </Button>
                                </div>

                                {loginError && (
                                    <div className="alert alert-danger mt-3 mb-0" role="alert">
                                        {loginError}
                                    </div>
                                )}
                            </Form>

                            <div className="text-center mt-4">
                                <Link to="/login" className="text-primary">
                                    Return to Regular Login
                                </Link>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            

        </div>
    );
}

export default AdminLogin;
