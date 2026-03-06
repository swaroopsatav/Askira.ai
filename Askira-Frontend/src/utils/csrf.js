/**
 * CSRF Token Utility
 * 
 * This module provides functions to manage CSRF tokens in the application.
 * It handles getting, setting, and validating CSRF tokens from both cookies and meta tags.
 */

import Cookies from 'js-cookie';

/**
 * Get the CSRF token from cookies or meta tags
 * @returns {string|null} The CSRF token or null if not found
 */
export const getCSRFToken = () => {
  try {
    // First try to get from meta tag (common in Django templates)
    const metaTag = document.querySelector('meta[name="csrf-token"]');
    if (metaTag && metaTag.content) {
      console.log('[CSRF] Token found in meta tag');
      return metaTag.content;
    }

    // Then try to get from cookies
    const name = 'csrftoken=';
    const decodedCookie = decodeURIComponent(document.cookie);
    const cookieArray = decodedCookie.split(';');
    
    for (let i = 0; i < cookieArray.length; i++) {
      let cookie = cookieArray[i].trim();
      if (cookie.indexOf(name) === 0) {
        const token = cookie.substring(name.length);
        console.log('[CSRF] Token found in cookies');
        return token;
      }
    }
    
    console.log('[CSRF] No CSRF token found');
    return null;
  } catch (error) {
    console.error('[CSRF] Error getting CSRF token:', error);
    return null;
  }
};

/**
 * Set the CSRF token in cookies and meta tags
 * @param {string} token - The CSRF token to set
 */
export const setCSRFToken = (token) => {
  if (!token) {
    console.warn('[CSRF] Attempted to set empty CSRF token');
    return;
  }

  try {
    // Set in cookies
    const date = new Date();
    date.setTime(date.getTime() + (7 * 24 * 60 * 60 * 1000)); // 1 week
    const expires = '; expires=' + date.toUTCString();
    const domain = window.location.hostname === 'localhost' ? '' : `; domain=.${window.location.hostname}`;
    
    // Set the cookie with all necessary attributes
    document.cookie = `csrftoken=${token}${expires}; path=/${domain}; SameSite=Lax`;
    
    // Also set in meta tags for frameworks that expect it there
    let metaTag = document.querySelector('meta[name="csrf-token"]');
    if (!metaTag) {
      metaTag = document.createElement('meta');
      metaTag.name = 'csrf-token';
      document.head.appendChild(metaTag);
    }
    metaTag.content = token;
    
    console.log('[CSRF] Token set in cookies and meta tags');
  } catch (error) {
    console.error('[CSRF] Error setting CSRF token:', error);
    throw new Error('Failed to set CSRF token: ' + error.message);
  }
};

/**
 * Ensure we have a valid CSRF token by making a request to the server if needed
 * @returns {Promise<string>} The CSRF token
 * @throws {Error} If the token cannot be obtained
 */
export const ensureCSRFToken = async () => {
  try {
    console.group('[CSRF] ensureCSRFToken');
    
    // First try to get existing token
    let token = getCSRFToken();
    
    if (token) {
      console.log('[CSRF] Using existing CSRF token');
      console.groupEnd();
      return token;
    }
    
    console.log('[CSRF] No CSRF token found, fetching a new one...');
    
    // Make a request to get a new CSRF token
    const csrfUrl = `${window.location.origin}/api/v1/core/csrf/`;
    console.log(`[CSRF] Fetching CSRF token from: ${csrfUrl}`);
    
    const response = await fetch(csrfUrl, {
      method: 'GET',
      credentials: 'include',
      headers: {
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
      },
    });
    
    console.log(`[CSRF] Response status: ${response.status} ${response.statusText}`);
    
    if (!response.ok) {
      const errorText = await response.text();
      console.error('[CSRF] Error response:', errorText);
      throw new Error(`Failed to get CSRF token: ${response.status} ${response.statusText}`);
    }
    
    // Parse the response to get the token from the body
    const data = await response.json().catch(e => {
      console.error('[CSRF] Failed to parse JSON response:', e);
      throw new Error('Invalid JSON response from CSRF endpoint');
    });
    
    console.log('[CSRF] CSRF response data:', data);
    
    // Try to get the token from the response body first
    if (data.csrf_token || data.csrfToken) {
      token = data.csrf_token || data.csrfToken;
      console.log('[CSRF] Setting CSRF token from response body');
      setCSRFToken(token);
    } else {
      // Fallback to getting the token from cookies
      console.log('[CSRF] No token in response body, checking cookies...');
      token = getCSRFToken();
      if (!token) {
        throw new Error('CSRF token not found in response body or cookies');
      }
      console.log('[CSRF] CSRF token found in cookies');
    }
    
    if (!token) {
      throw new Error('Could not obtain CSRF token: No token received');
    }
    
    console.log('[CSRF] Successfully obtained CSRF token');
    console.groupEnd();
    return token;
  } catch (error) {
    console.error('[CSRF] Error ensuring CSRF token:', error);
    console.groupEnd();
    
    // Enhance the error with more context
    const enhancedError = new Error(`CSRF token initialization failed: ${error.message}`);
    enhancedError.originalError = error;
    enhancedError.isCSRFError = true;
    
    throw enhancedError;
  }
};

/**
 * Check if the current request is a CSRF-safe method
 * @param {string} method - The HTTP method to check
 * @returns {boolean} True if the method is CSRF-safe
 */
export const isCSRFSafeMethod = (method) => {
  return ['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(method.toUpperCase());
};
