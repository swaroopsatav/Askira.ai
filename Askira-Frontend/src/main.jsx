// Import polyfills for browser compatibility
import 'core-js/stable';
import 'regenerator-runtime/runtime';

// Polyfill for requestIdleCallback for older browsers
if (!('requestIdleCallback' in window)) {
  window.requestIdleCallback = function(callback) {
    return setTimeout(function() {
      const start = Date.now();
      callback({
        didTimeout: false,
        timeRemaining: function() {
          return Math.max(0, 50 - (Date.now() - start));
        }
      });
    }, 1);
  };
}

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import { optimizeAssets } from './utils/assetOptimization'
import { initAPM } from './utils/apm'

// Check if we're in a browser environment
const isBrowser = typeof window !== 'undefined' && typeof document !== 'undefined';

// Initialize performance monitoring and asset optimization
const initApp = () => {
  try {
    // Only run optimizations in production and in browser
    if (isBrowser && process.env.NODE_ENV === 'production') {
      optimizeAssets();
    }
    
    // Initialize APM if in browser
    if (isBrowser) {
      initAPM();
      
      // Report initial page load timing using PerformanceNavigationTiming API
      const reportPageLoad = () => {
        try {
          // Check if performance API is available
          if (typeof performance === 'undefined') {
            console.debug('Performance API not available');
            return;
          }
          
          let timing = null;
          
          // Try to use the newer PerformanceNavigationTiming API if available
          if (performance.getEntriesByType) {
            try {
              const navigationEntries = performance.getEntriesByType('navigation');
              if (navigationEntries.length > 0) {
                const navEntry = navigationEntries[0];
                timing = {
                  TTFB: Math.round(navEntry.responseStart - navEntry.requestStart),
                  DOMContentLoaded: Math.round(navEntry.domContentLoadedEventEnd - navEntry.startTime),
                  LoadComplete: Math.round(navEntry.loadEventEnd - navEntry.startTime)
                };
                console.debug('Page load timing (Navigation Timing API v2):', timing);
              }
            } catch (e) {
              console.debug('Navigation Timing API v2 not available, falling back to legacy API');
            }
          }
          
          // Fallback to legacy timing API if needed
          if (!timing && performance.timing) {
            const pt = performance.timing;
            timing = {
              TTFB: Math.round(pt.responseStart - pt.requestStart),
              DOMContentLoaded: Math.round(pt.domContentLoadedEventEnd - pt.navigationStart),
              LoadComplete: Math.round(pt.loadEventEnd - pt.navigationStart)
            };
            console.debug('Page load timing (legacy):', timing);
          }
          
          // Report to APM if available
          if (timing && window.apm) {
            window.apm.addLabels({
              'page.load.ttfb': timing.TTFB,
              'page.load.domContentLoaded': timing.DOMContentLoaded,
              'page.load.complete': timing.LoadComplete
            });
          }
        } catch (error) {
          console.error('Error reporting page load timing:', error);
        }
      };

      // Wait for page to be fully loaded
      if (document.readyState === 'complete') {
        reportPageLoad();
      } else {
        window.addEventListener('load', reportPageLoad);
      }
    }
  } catch (error) {
    console.error('Error initializing application:', error);
  }
};

// Start the application
initApp();

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>
)
