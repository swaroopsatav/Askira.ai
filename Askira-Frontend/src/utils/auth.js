import Cookies from 'js-cookie';

// Token keys
const ACCESS_TOKEN_KEY = 'access_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

// Get the authentication token
export const getAuthToken = () => {
  return localStorage.getItem(ACCESS_TOKEN_KEY) || sessionStorage.getItem(ACCESS_TOKEN_KEY) || '';
};

// Get the refresh token
export const getRefreshToken = () => {
  return localStorage.getItem(REFRESH_TOKEN_KEY) || sessionStorage.getItem(REFRESH_TOKEN_KEY) || '';
};

// Set the authentication tokens
export const setAuthTokens = (accessToken, refreshToken = null, rememberMe = false) => {
  const storage = rememberMe ? localStorage : sessionStorage;
  
  // Clear existing tokens from both storages
  clearAuthTokens();
  
  // Set new tokens in the appropriate storage
  storage.setItem(ACCESS_TOKEN_KEY, accessToken);
  if (refreshToken) {
    storage.setItem(REFRESH_TOKEN_KEY, refreshToken);
  }
  
  // For backward compatibility, also set in cookies
  const cookieOptions = {
    secure: window.location.protocol === 'https:',
    sameSite: 'Lax',
    expires: rememberMe ? 7 : undefined // 7 days if remember me is true
  };
  
  Cookies.set(ACCESS_TOKEN_KEY, accessToken, cookieOptions);
  if (refreshToken) {
    Cookies.set(REFRESH_TOKEN_KEY, refreshToken, cookieOptions);
  }
};

// Remove all authentication tokens
export const clearAuthTokens = () => {
  // Clear from both storage mechanisms
  [localStorage, sessionStorage].forEach(storage => {
    storage.removeItem(ACCESS_TOKEN_KEY);
    storage.removeItem(REFRESH_TOKEN_KEY);
  });
  
  // Clear from cookies
  Cookies.remove(ACCESS_TOKEN_KEY);
  Cookies.remove(REFRESH_TOKEN_KEY);
};

// Check if user is authenticated
export const isAuthenticated = () => {
  return !!getAuthToken();
};

// Check if we have a valid refresh token
export const hasRefreshToken = () => {
  return !!getRefreshToken();
};
