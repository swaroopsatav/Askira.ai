/**
 * Utility functions for social authentication
 */

/**
 * Initialize the Facebook SDK
 * This function should be called once when the application starts
 */
export const initFacebookSDK = () => {
  // Skip if running in a non-browser environment or if FB SDK is already loaded
  if (typeof window === 'undefined' || window.fbAsyncInit) return;

  // Get the Facebook App ID from environment variables
  const appId = import.meta.env.VITE_FACEBOOK_APP_ID || '1234202251475297';

  // Initialize the Facebook SDK
  window.fbAsyncInit = function() {
    FB.init({
      appId: appId,
      cookie: true,
      xfbml: true,
      version: 'v18.0'
    });
    
    FB.AppEvents.logPageView();
  };

  // Load the Facebook SDK asynchronously
  (function(d, s, id) {
    var js, fjs = d.getElementsByTagName(s)[0];
    if (d.getElementById(id)) return;
    js = d.createElement(s); js.id = id;
    js.src = "https://connect.facebook.net/en_US/sdk.js";
    fjs.parentNode.insertBefore(js, fjs);
  }(document, 'script', 'facebook-jssdk'));

  console.log('Facebook SDK initialized with App ID:', appId);
};