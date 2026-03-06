/**
 * Gets the authentication header with JWT token
 * @returns {Object} The authorization header
 */
export const getAuthHeader = () => {
    // Get the token from localStorage
    const token = localStorage.getItem('token');
    
    if (token) {
        return { 
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        };
    }
    
    return {};
};

/**
 * Saves the JWT token to localStorage
 * @param {string} token - The JWT token to save
 */
export const setAuthToken = (token) => {
    if (token) {
        localStorage.setItem('token', token);
    } else {
        localStorage.removeItem('token');
    }
};

/**
 * Removes the JWT token from localStorage
 */
export const removeAuthToken = () => {
    localStorage.removeItem('token');
};

/**
 * Checks if the user is authenticated
 * @returns {boolean} True if authenticated, false otherwise
 */
export const isAuthenticated = () => {
    const token = localStorage.getItem('token');
    return !!token;
};

export default {
    getAuthHeader,
    setAuthToken,
    removeAuthToken,
    isAuthenticated
};
