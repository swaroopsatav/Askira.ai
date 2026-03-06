// Lazy Loading Utility
// This file provides utilities for optimizing component loading

import React, { lazy, Suspense, useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';

/**
 * Enhanced lazy loading with retry capability, error boundary, and performance tracking
 * 
 * @param {Function} importFunc - Dynamic import function
 * @param {Object} options - Configuration options
 * @returns {React.LazyExoticComponent} - Lazy loaded component
 */
export const lazyWithRetry = (importFunc, options = {}) => {
  const {
    retryCount = 3,
    retryDelay = 1500,
    fallback = null,
    chunkName = '',
    priority = 'low', // 'critical', 'high', 'medium', 'low'
    prefetch = false,
    preload = false
  } = options;

  // Preload critical components immediately
  if (priority === 'critical' || preload) {
    // Use requestIdleCallback for non-critical preloading
    if (typeof window !== 'undefined') {
      if (priority === 'critical') {
        // Load critical components immediately
        importFunc().catch(err => console.warn(`Failed to preload critical component: ${chunkName}`, err));
      } else if ('requestIdleCallback' in window) {
        // Use idle time to preload other components
        window.requestIdleCallback(() => {
          importFunc().catch(err => console.warn(`Failed to preload component: ${chunkName}`, err));
        });
      }
    }
  }

  const LazyComponent = lazy(() => {
    // Track component load time
    const startTime = performance.now();
    let retriesLeft = retryCount;

    const retry = async () => {
      try {
        const result = await importFunc();

        // Report successful load time
        const loadTime = performance.now() - startTime;
        if (window.reportPerformanceMetric) {
          window.reportPerformanceMetric({
            name: 'COMPONENT_LOAD_TIME',
            value: loadTime,
            component: chunkName,
            retries: retryCount - retriesLeft
          });
        }

        return result;
      } catch (error) {
        if (retriesLeft === 0) {
          // Log the error to the performance monitoring system
          if (window.reportPerformanceError) {
            window.reportPerformanceError('CHUNK_LOAD_ERROR', {
              chunkName,
              error: error.message,
              loadTime: performance.now() - startTime
            });
          }
          throw error;
        }

        // Use exponential backoff for retries
        const backoffDelay = retryDelay * Math.pow(2, retryCount - retriesLeft);

        // Wait for backoffDelay ms before retrying
        await new Promise(resolve => setTimeout(resolve, backoffDelay));
        retriesLeft -= 1;

        // Log retry attempt
        console.warn(`Retrying chunk load for ${chunkName}, attempts left: ${retriesLeft}`);

        return retry();
      }
    };

    return retry();
  });

  if (!fallback) {
    return LazyComponent;
  }

  // Return a component that handles the Suspense and error boundary
  return (props) => {
    const [loadStartTime, setLoadStartTime] = useState(0);

    // Track when component starts loading
    useEffect(() => {
      setLoadStartTime(performance.now());

      // Report component mount attempt
      if (window.reportPerformanceMetric) {
        window.reportPerformanceMetric({
          name: 'COMPONENT_MOUNT_ATTEMPT',
          component: chunkName
        });
      }

      return () => {
        // Report component unmount
        if (loadStartTime > 0 && window.reportPerformanceMetric) {
          window.reportPerformanceMetric({
            name: 'COMPONENT_UNMOUNT',
            value: performance.now() - loadStartTime,
            component: chunkName
          });
        }
      };
    }, []);

    return (
      <Suspense fallback={fallback}>
        <ErrorBoundary componentName={chunkName}>
          <LazyComponent {...props} />
        </ErrorBoundary>
      </Suspense>
    );
  };
};

/**
 * Error boundary component for lazy loaded components
 */
class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null, retryCount: 0 };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    this.setState({ errorInfo });

    // Log the error to the performance monitoring system
    if (window.reportPerformanceError) {
      window.reportPerformanceError('COMPONENT_LOAD_ERROR', {
        error: error.message,
        componentStack: errorInfo.componentStack,
        componentName: this.props.componentName || 'unknown'
      });
    }
    console.error('Error loading component:', error, errorInfo);
  }

  handleRetry = () => {
    this.setState(prevState => ({
      hasError: false,
      error: null,
      errorInfo: null,
      retryCount: prevState.retryCount + 1
    }));
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="p-4 bg-red-50 border border-red-200 rounded-md">
          <h3 className="text-lg font-medium text-red-800">Failed to load component</h3>
          <p className="mt-2 text-sm text-red-700">
            {this.state.error?.message || 'An unexpected error occurred.'}
          </p>
          <div className="mt-3 flex space-x-3">
            <button
              className="px-4 py-2 bg-red-100 text-red-800 rounded hover:bg-red-200"
              onClick={this.handleRetry}
            >
              Try Again
            </button>
            <button
              className="px-4 py-2 bg-gray-100 text-gray-800 rounded hover:bg-gray-200"
              onClick={() => window.location.reload()}
            >
              Refresh Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

/**
 * Hook to prefetch components based on the current route
 * 
 * @param {Object} routeConfig - Configuration of routes and components to prefetch
 */
export const usePrefetchOnRoute = (routeConfig) => {
  const location = useLocation();

  useEffect(() => {
    const currentPath = location.pathname;

    // Find matching routes
    Object.entries(routeConfig).forEach(([routePattern, importFuncs]) => {
      // Simple pattern matching (can be enhanced with path-to-regexp)
      if (
        (routePattern === '*') || // Prefetch on all routes
        (routePattern === currentPath) || // Exact match
        (routePattern.endsWith('*') && currentPath.startsWith(routePattern.slice(0, -1))) // Wildcard match
      ) {
        // Prefetch all components for this route
        if (Array.isArray(importFuncs)) {
          importFuncs.forEach(importFunc => {
            // Use requestIdleCallback to avoid blocking the main thread
            if ('requestIdleCallback' in window) {
              window.requestIdleCallback(() => {
                importFunc().catch(err => console.warn('Failed to prefetch component', err));
              });
            } else {
              // Fallback to setTimeout
              setTimeout(() => {
                importFunc().catch(err => console.warn('Failed to prefetch component', err));
              }, 1000);
            }
          });
        }
      }
    });
  }, [location.pathname, routeConfig]);
};

/**
 * Hook to prefetch components based on user interactions
 * 
 * @param {Object} interactionConfig - Configuration of interactions and components to prefetch
 */
export const usePrefetchOnInteraction = (interactionConfig) => {
  useEffect(() => {
    const prefetchHandlers = {};

    // Set up event listeners for each interaction type
    Object.entries(interactionConfig).forEach(([interactionType, config]) => {
      const { selector, event = 'mouseover', importFuncs, delay = 300 } = config;

      if (!selector || !importFuncs || !Array.isArray(importFuncs)) return;

      let timer;

      const handleInteraction = () => {
        // Debounce the prefetch
        clearTimeout(timer);
        timer = setTimeout(() => {
          importFuncs.forEach(importFunc => {
            importFunc().catch(err => console.warn('Failed to prefetch component on interaction', err));
          });
        }, delay);
      };

      // Add event listeners to all matching elements
      document.querySelectorAll(selector).forEach(element => {
        element.addEventListener(event, handleInteraction, { passive: true });

        // Store handler for cleanup
        if (!prefetchHandlers[selector]) {
          prefetchHandlers[selector] = [];
        }
        prefetchHandlers[selector].push({ element, event, handler: handleInteraction });
      });
    });

    // Cleanup function
    return () => {
      // Remove all event listeners
      Object.values(prefetchHandlers).forEach(handlers => {
        handlers.forEach(({ element, event, handler }) => {
          if (element) {
            element.removeEventListener(event, handler);
          }
        });
      });
    };
  }, [interactionConfig]);
};

/**
 * Preload a component to improve perceived performance
 * 
 * @param {Function} importFunc - Dynamic import function
 * @param {Object} options - Additional options
 * @returns {Promise} - Promise that resolves when the component is loaded
 */
export const preloadComponent = (importFunc, options = {}) => {
  const { priority = 'medium' } = options;

  // Use different strategies based on priority
  if (priority === 'high' || priority === 'critical') {
    // Load immediately for high priority components
    return importFunc();
  } else {
    // Use requestIdleCallback for medium/low priority components
    return new Promise((resolve, reject) => {
      if ('requestIdleCallback' in window) {
        window.requestIdleCallback(() => {
          importFunc().then(resolve).catch(reject);
        });
      } else {
        // Fallback to setTimeout
        setTimeout(() => {
          importFunc().then(resolve).catch(reject);
        }, priority === 'medium' ? 100 : 500);
      }
    });
  }
};

/**
 * Create a component that will be lazy loaded with a loading indicator
 * 
 * @param {Function} importFunc - Dynamic import function
 * @param {React.ReactNode} loadingComponent - Component to show while loading
 * @param {string} chunkName - Name of the chunk for monitoring
 * @param {Object} options - Additional options
 * @returns {React.LazyExoticComponent} - Lazy loaded component
 */
export const createLazyComponent = (importFunc, loadingComponent, chunkName = '', options = {}) => {
  return lazyWithRetry(importFunc, {
    fallback: loadingComponent,
    chunkName,
    ...options
  });
};

/**
 * Loading component with customizable appearance and skeleton loading
 * 
 * @param {Object} props - Component props
 * @returns {React.ReactNode} - Loading component
 */
export const LoadingComponent = ({ 
  size = 'md', 
  message = 'Loading...', 
  fullScreen = false,
  type = 'spinner', // 'spinner', 'skeleton', 'progress'
  progress = 0,
  delay = 300, // Delay before showing loading indicator to prevent flashing
  minDuration = 500 // Minimum duration to show loading indicator
}) => {
  const [showLoading, setShowLoading] = useState(false);

  // Only show loading indicator after a delay to prevent flashing
  useEffect(() => {
    const timer = setTimeout(() => {
      setShowLoading(true);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay]);

  // If we haven't reached the delay threshold, render nothing
  if (!showLoading) {
    return null;
  }

  const sizeClasses = {
    sm: 'h-6 w-6 border-2',
    md: 'h-10 w-10 border-2',
    lg: 'h-16 w-16 border-4',
    xl: 'h-24 w-24 border-4'
  };

  const renderLoadingIndicator = () => {
    switch (type) {
      case 'spinner':
        return (
          <div className={`animate-spin rounded-full ${sizeClasses[size]} border-t-blue-500 border-r-transparent border-b-blue-500 border-l-transparent`}></div>
        );
      case 'skeleton':
        return (
          <div className="w-full space-y-3">
            <div className="h-4 bg-gray-200 rounded animate-pulse"></div>
            <div className="h-4 bg-gray-200 rounded animate-pulse w-5/6"></div>
            <div className="h-4 bg-gray-200 rounded animate-pulse w-4/6"></div>
          </div>
        );
      case 'progress':
        return (
          <div className="w-full">
            <div className="w-full h-2 bg-gray-200 rounded">
              <div 
                className="h-full bg-blue-500 rounded transition-all duration-300 ease-in-out" 
                style={{ width: `${progress}%` }}
              ></div>
            </div>
            <p className="text-xs text-center mt-1">{progress}%</p>
          </div>
        );
      default:
        return (
          <div className={`animate-spin rounded-full ${sizeClasses[size]} border-t-blue-500 border-r-transparent border-b-blue-500 border-l-transparent`}></div>
        );
    }
  };

  if (fullScreen) {
    return (
      <div className="fixed inset-0 flex flex-col items-center justify-center bg-white bg-opacity-90 z-50">
        {renderLoadingIndicator()}
        {message && <p className="mt-4 text-gray-700">{message}</p>}
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center p-4">
      {renderLoadingIndicator()}
      {message && <p className="mt-2 text-gray-700">{message}</p>}
    </div>
  );
};
