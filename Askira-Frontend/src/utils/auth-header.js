import Cookies from 'js-cookie';

export function authHeader() {
    // Get the access token from cookies
    const accessToken = Cookies.get('access_token');
    
    // If token exists, return the authorization header
    if (accessToken) {
        return { 
            'Authorization': `Bearer ${accessToken}`,
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        };
    } else {
        // Return headers without authorization if no token
        return {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        };
    }
}

export function getAuthToken() {
    return Cookies.get('access_token');
}

export function isAuthenticated() {
    return !!Cookies.get('access_token');
}

export function logout() {
    // Remove all auth related cookies
    Cookies.remove('access_token');
    Cookies.remove('refresh_token');
    // Redirect to login page or home page
    window.location.href = '/login';
}
