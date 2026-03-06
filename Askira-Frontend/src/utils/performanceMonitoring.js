// Performance Monitoring Utility
// This file provides utilities for monitoring application performance
import React from 'react';

// Safe access to performance.now()
const safePerformanceNow = () => {
  return (typeof performance !== 'undefined' && typeof performance.now === 'function') 
    ? performance.now() 
    : Date.now();
};

// Initialize performance monitoring
export const initPerformanceMonitoring = () => {
  // Register performance observers
  registerPerformanceObservers();

  // Track initial page load
  trackPageLoad();

  // Track route changes if using a router
  trackRouteChanges();
};

// Register performance observers to collect metrics
const registerPerformanceObservers = () => {
  if (typeof PerformanceObserver === 'undefined') {
    console.warn('PerformanceObserver is not supported in this browser');
    return;
  }

  // Check for supported entry types
  const supportedEntryTypes = PerformanceObserver.supportedEntryTypes || [];
  
  // Paint timing observer (First Paint, First Contentful Paint)
  if (supportedEntryTypes.includes('paint')) {
    try {
      const paintObserver = new PerformanceObserver((entryList) => {
        for (const entry of entryList.getEntries()) {
          const metric = {
            name: entry.name,
            value: entry.startTime,
            rating: getRating(entry.name, entry.startTime),
          };
          reportPerformanceMetric(metric);
        }
      });
      paintObserver.observe({ type: 'paint', buffered: true });
    } catch (error) {
      console.warn('Failed to register paint observer:', error);
    }
  }

  // Largest Contentful Paint observer
  if (supportedEntryTypes.includes('largest-contentful-paint')) {
    try {
      const lcpObserver = new PerformanceObserver((entryList) => {
        const entries = entryList.getEntries();
        if (entries.length > 0) {
          const lastEntry = entries[entries.length - 1];
          const metric = {
            name: 'LCP',
            value: lastEntry.startTime,
            rating: getRating('LCP', lastEntry.startTime)
          };
          reportPerformanceMetric(metric);
        }
      });
      lcpObserver.observe({ type: 'largest-contentful-paint', buffered: true });
    } catch (error) {
      console.warn('Failed to register LCP observer:', error);
    }
  }

  // First Input Delay observer
  if (supportedEntryTypes.includes('first-input')) {
    try {
      const fidObserver = new PerformanceObserver((entryList) => {
        for (const entry of entryList.getEntries()) {
          const metric = {
            name: 'FID',
            value: entry.processingStart - entry.startTime,
            rating: getRating('FID', entry.processingStart - entry.startTime),
          };
          reportPerformanceMetric(metric);
        }
      });
      fidObserver.observe({ type: 'first-input', buffered: true });
    } catch (error) {
      console.warn('Failed to register FID observer:', error);
    }
  }

  // Cumulative Layout Shift observer
  if (supportedEntryTypes.includes('layout-shift')) {
    try {
      const layoutShiftObserver = new PerformanceObserver((list) => {
        const entries = list.getEntries();
        for (const entry of entries) {
          if (!entry.hadRecentInput) {
            const value = entry.value;
            const metric = {
              name: 'CLS',
              value: value,
              rating: getRating('CLS', value),
            };
            reportPerformanceMetric(metric);

            // Log CLS for debugging
            console.log('CLS:', value);
            
            // Trigger alert if CLS is too high
            if (value > 0.1) { // Threshold for CLS
              triggerAlert('HIGH_LAYOUT_SHIFT', value);
            }
          }
        }
      });
      
      layoutShiftObserver.observe({ type: 'layout-shift', buffered: true });
    } catch (e) {
      console.warn('Failed to observe layout shifts:', e);
    }
  }

  // Long Tasks observer
  if (supportedEntryTypes.includes('longtask')) {
    try {
      const longTaskObserver = new PerformanceObserver((list) => {
        const entries = list.getEntries();
        for (const entry of entries) {
          const metric = {
            name: 'LONG_TASK',
            value: entry.duration,
            startTime: entry.startTime,
            attribution: entry.attribution,
          };
          reportPerformanceMetric(metric);

          // Log long tasks for debugging
          console.debug('Long task detected:', entry);
          
          // Trigger alert for long tasks
          if (entry.duration > 100) { // Threshold in ms
            triggerAlert('LONG_TASK', entry.duration);
          }
        }
      });
      
      longTaskObserver.observe({ entryTypes: ['longtask'] });
    } catch (e) {
      console.warn('Failed to observe long tasks:', e);
    }
  }

  // Resource timing observer
  if (supportedEntryTypes.includes('resource')) {
    try {
      const resourceObserver = new PerformanceObserver((entryList) => {
        for (const entry of entryList.getEntries()) {
          if (entry.initiatorType === 'fetch' || entry.initiatorType === 'xmlhttprequest') {
            const metric = {
              name: 'API_CALL',
              value: entry.duration,
              url: entry.name,
              startTime: entry.startTime,
            };
            reportPerformanceMetric(metric);
          }
        }
      });

      resourceObserver.observe({ type: 'resource', buffered: true });
    } catch (e) {
      console.warn('Failed to observe resource timing:', e);
    }
  }
};

// Track initial page load performance
const trackPageLoad = () => {
  window.addEventListener('load', () => {
    // Use Navigation Timing API
    if (performance.getEntriesByType) {
      const navigationEntries = performance.getEntriesByType('navigation');
      if (navigationEntries.length > 0) {
        const navigationTiming = navigationEntries[0];
        const metrics = [
          {
            name: 'TTFB',
            value: navigationTiming.responseStart - navigationTiming.requestStart,
            rating: getRating('TTFB', navigationTiming.responseStart - navigationTiming.requestStart),
          },
          {
            name: 'DOM_LOAD',
            value: navigationTiming.domContentLoadedEventEnd - navigationTiming.fetchStart,
            rating: getRating('DOM_LOAD', navigationTiming.domContentLoadedEventEnd - navigationTiming.fetchStart),
          },
          {
            name: 'LOAD',
            value: navigationTiming.loadEventEnd - navigationTiming.fetchStart,
            rating: getRating('LOAD', navigationTiming.loadEventEnd - navigationTiming.fetchStart),
          },
        ];

        metrics.forEach(reportPerformanceMetric);
      }
    }
  });
};

// Track route changes for SPA
const trackRouteChanges = () => {
  let lastNavigationStart = 0;

  // Create a function to track route change completion
  const trackRouteChangeComplete = () => {
    const now = safePerformanceNow();
    const routeChangeTime = now - lastNavigationStart;

    reportPerformanceMetric({
      name: 'ROUTE_CHANGE',
      value: routeChangeTime,
      rating: getRating('ROUTE_CHANGE', routeChangeTime),
    });
  };

  // Track route changes by listening to history API
  const originalPushState = history.pushState;
  const originalReplaceState = history.replaceState;

  history.pushState = function() {
    lastNavigationStart = safePerformanceNow();
    originalPushState.apply(this, arguments);

    // Use requestAnimationFrame to detect when the DOM has updated
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        trackRouteChangeComplete();
      });
    });
  };

  history.replaceState = function() {
    lastNavigationStart = safePerformanceNow();
    originalReplaceState.apply(this, arguments);

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        trackRouteChangeComplete();
      });
    });
  };

  // Also track popstate events (back/forward navigation)
  window.addEventListener('popstate', () => {
    lastNavigationStart = safePerformanceNow();

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        trackRouteChangeComplete();
      });
    });
  });
};

// Get performance rating (good, needs improvement, poor)
const getRating = (metricName, value) => {
  // Thresholds based on Web Vitals recommendations
  const thresholds = {
    'FCP': { good: 1800, poor: 3000 },
    'LCP': { good: 2500, poor: 4000 },
    'FID': { good: 100, poor: 300 },
    'CLS': { good: 0.1, poor: 0.25 },
    'TTFB': { good: 200, poor: 600 },
    'LOAD': { good: 2500, poor: 4000 },
    'DOM_LOAD': { good: 2000, poor: 3500 },
    'ROUTE_CHANGE': { good: 300, poor: 1000 },
  };

  const threshold = thresholds[metricName] || { good: 1000, poor: 3000 };

  if (value <= threshold.good) return 'good';
  if (value <= threshold.poor) return 'needs-improvement';
  return 'poor';
};

// Throttle metrics POSTs to avoid 429 errors
let lastMetricsSent = 0;
const METRICS_THROTTLE_MS = 10000; // 10 seconds

// Report performance metric to monitoring service
export const reportPerformanceMetric = (metric) => {
  const now = Date.now();
  if (now - lastMetricsSent < METRICS_THROTTLE_MS) {
    // Too soon, skip this metric
    return;
  }
  lastMetricsSent = now;

  // Log to console in development
  if (process.env.NODE_ENV === 'development') {
    console.log(`Performance Metric: ${metric.name}`, metric);
  }

  // Send to backend API
  sendToBackend('http://localhost:8000/api/v1/core/metrics', metric);

  // Send to APM service if configured
  sendToAPM(metric);

  // Check if metric is poor and needs alerting
  if (metric.rating === 'poor') {
    triggerPerformanceAlert(metric);
  }
};

// Send metrics to backend API
const sendToBackend = (endpoint, data) => {
  try {
    // Add user and session context if available
    const enhancedData = {
      ...data,
      url: window.location.href,
      userAgent: navigator.userAgent,
      timestamp: Date.now(),
      sessionId: getSessionId(),
      screenSize: {
        width: window.screen.width,
        height: window.screen.height
      },
      viewportSize: {
        width: window.innerWidth,
        height: window.innerHeight
      },
      devicePixelRatio: window.devicePixelRatio,
      connectionType: navigator.connection ? navigator.connection.effectiveType : 'unknown',
      language: navigator.language,
      platform: navigator.platform,
      // If you have user authentication, you could include a user ID here
      // userId: getUserId(), // Implement this function to get the current user's ID
    };

    // Use Beacon API for metrics to avoid blocking the main thread
    // and to ensure data is sent even during page unload
    if (navigator.sendBeacon) {
      const blob = new Blob([JSON.stringify(enhancedData)], {type : 'application/json'});
      navigator.sendBeacon(endpoint, blob);
    } else {
      // Fallback to fetch for browsers that don't support Beacon
      fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(enhancedData),
        // Use keepalive to ensure the request completes even if the page unloads
        keepalive: true
      }).catch(err => {
        console.error('Error sending metric to backend:', err);
      });
    }
  } catch (error) {
    console.error('Error preparing metric for backend:', error);
  }
};

// Get or create a unique session ID
const getSessionId = () => {
  let sessionId = sessionStorage.getItem('performance_session_id');
  if (!sessionId) {
    sessionId = `${Date.now()}-${Math.random().toString(36).substring(2, 15)}`;
    sessionStorage.setItem('performance_session_id', sessionId);
  }
  return sessionId;
};

// Performance alerting with improved error handling and thresholds
function triggerAlert(type, value) {
  try {
    // Skip alerting in development to reduce console noise
    if (process.env.NODE_ENV === 'development') {
      return;
    }
    
    const alerts = [];
    const thresholds = {
      HIGH_ERROR_RATE: 0.05, // 5% error rate threshold
      LONG_TASK: 100, // 100ms threshold
      HIGH_LAYOUT_SHIFT: 0.1, // 0.1 threshold for CLS
    };
    
    // Only trigger alerts if the value exceeds the threshold
    if (type === 'HIGH_ERROR_RATE' && value > thresholds.HIGH_ERROR_RATE) {
      alerts.push({ 
        type, 
        value, 
        threshold: thresholds.HIGH_ERROR_RATE,
        message: `High error rate detected: ${(value * 100).toFixed(2)}% (threshold: ${thresholds.HIGH_ERROR_RATE * 100}%)`,
        timestamp: new Date().toISOString()
      });
    } else if (type === 'LONG_TASK' && value > thresholds.LONG_TASK) {
      alerts.push({ 
        type, 
        value, 
        threshold: thresholds.LONG_TASK,
        message: `Long task detected: ${value.toFixed(2)}ms (threshold: ${thresholds.LONG_TASK}ms)`,
        timestamp: new Date().toISOString()
      });
    } else if (type === 'HIGH_LAYOUT_SHIFT' && value > thresholds.HIGH_LAYOUT_SHIFT) {
      alerts.push({ 
        type, 
        value, 
        threshold: thresholds.HIGH_LAYOUT_SHIFT,
        message: `High layout shift detected: ${value.toFixed(4)} (threshold: ${thresholds.HIGH_LAYOUT_SHIFT})`,
        timestamp: new Date().toISOString()
      });
    }
    
    // Log alerts to console with appropriate log level
    alerts.forEach(alert => {
      const logMessage = `[Performance Alert] ${alert.message}`;
      
      if (type === 'HIGH_ERROR_RATE') {
        console.error(logMessage, alert);
      } else {
        console.warn(logMessage, alert);
      }
      
      // Send to backend for monitoring
      if (typeof sendToBackend === 'function') {
        sendToBackend('/api/performance/alerts', {
          ...alert,
          sessionId: getSessionId(),
          userAgent: navigator.userAgent,
          url: window.location.href
        }).catch(error => {
          console.error('Failed to send performance alert to backend:', error);
        });
      }
    });
  } catch (error) {
    console.error('Error in performance alerting:', error);
    
    // Send error to error tracking service if available
    if (typeof sendToBackend === 'function') {
      sendToBackend('/api/errors', {
        type: 'PERFORMANCE_ALERT_ERROR',
        error: error.message,
        stack: error.stack,
        timestamp: new Date().toISOString()
      }).catch(() => {});
    }
  }
}

// Send metrics to APM service
const sendToAPM = (metric) => {
  // Integration with popular APM services

  // New Relic integration
  if (window.newrelic) {
    window.newrelic.addPageAction('performance_metric', {
      name: metric.name,
      value: metric.value,
      rating: metric.rating,
      url: window.location.href
    });
  }

  // Datadog RUM integration
  if (window.DD_RUM) {
    window.DD_RUM.addTiming(metric.name, metric.value);
    window.DD_RUM.addAction('performance_metric', {
      name: metric.name,
      value: metric.value,
      rating: metric.rating
    });
  }

  // Google Analytics integration
  if (window.gtag) {
    window.gtag('event', 'performance_metric', {
      'event_category': 'Performance',
      'event_label': metric.name,
      'value': Math.round(metric.value),
      'metric_rating': metric.rating
    });
  }
};

// Trigger alert for poor performance
const triggerPerformanceAlert = (metric) => {
  // Log warning to console
  console.warn(`Performance Alert: ${metric.name} is poor (${metric.value}ms)`);

  // Disabled: No backend endpoint for alerts
  // sendToBackend('http://localhost:8000/api/v1/core/alerts', { ... });

  // Send to APM services with alert flag
  if (window.newrelic) {
    window.newrelic.noticeError(`Performance Alert: ${metric.name}`, {
      metric: metric.name,
      value: metric.value,
      rating: metric.rating
    });
  }

  if (window.DD_RUM) {
    window.DD_RUM.addError(`Performance Alert: ${metric.name}`, {
      metric: metric.name,
      value: metric.value,
      rating: metric.rating
    });
  }
};

// Utility to measure component render time
export const measureComponentRender = (componentName, callback) => {
  const startTime = safePerformanceNow();

  // Execute the callback (usually the render function)
  const result = callback();

  // Measure time after render
  const endTime = safePerformanceNow();
  const renderTime = endTime - startTime;

  reportPerformanceMetric({
    name: 'COMPONENT_RENDER',
    value: renderTime,
    component: componentName,
    rating: getRating('COMPONENT_RENDER', renderTime),
  });

  return result;
};

// Export a React hook for measuring component performance
export const useComponentPerformance = (componentName) => {
  if (typeof window !== 'undefined') {
    const startTime = safePerformanceNow();

    // Use React's useEffect for cleanup and measurement
    React.useEffect(() => {
      const mountTime = safePerformanceNow() - startTime;

      reportPerformanceMetric({
        name: 'COMPONENT_MOUNT',
        value: mountTime,
        component: componentName,
        rating: getRating('COMPONENT_MOUNT', mountTime),
      });

      return () => {
        reportPerformanceMetric({
          name: 'COMPONENT_UNMOUNT',
          value: safePerformanceNow() - startTime,
          component: componentName,
        });
      };
    }, []);
  }
};
