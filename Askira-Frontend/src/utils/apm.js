// Application Performance Monitoring (APM) Utility
// This file provides utilities for monitoring application performance

import {reportPerformanceMetric} from './performanceMonitoring';

/**
 * APM Configuration
 */
const APM_CONFIG = {
    // Enable/disable APM features
    enabled: true,
    // Service name for APM
    serviceName: 'Askira-frontend',
    // Environment (production, staging, development)
    environment: import.meta.env.MODE || 'development',
    // Sampling rate (0-1) - what percentage of transactions to capture
    samplingRate: import.meta.env.MODE === 'production' ? 0.1 : 1.0,
    // Distributed tracing enabled
    distributedTracingEnabled: true,
    // Alert thresholds
    alertThresholds: {
        pageLoad: 3000,      // 3 seconds
        apiResponse: 1000,    // 1 second
        routeChange: 500,     // 500ms
        resourceLoad: 2000,   // 2 seconds
        longTask: 100,        // 100ms
        memoryUsage: 0.8,     // 80% of available JS heap
        errorRate: 0.05,      // 5% error rate
        // Core Web Vitals thresholds
        LCP: 2500,            // Largest Contentful Paint: 2.5 seconds
        FID: 100,             // First Input Delay: 100ms
        CLS: 0.1,             // Cumulative Layout Shift: 0.1
        // Additional metrics
        TTFB: 600,            // Time to First Byte: 600ms
        FCP: 1800,            // First Contentful Paint: 1.8 seconds
        TTI: 3800,            // Time to Interactive: 3.8 seconds
    },
    // APM service configuration
    services: {
        newRelic: {
            enabled: !!import.meta.env.VITE_NEW_RELIC_LICENSE_KEY,
            appId: import.meta.env.VITE_NEW_RELIC_APP_ID,
            licenseKey: import.meta.env.VITE_NEW_RELIC_LICENSE_KEY,
        },
        datadog: {
            enabled: !!import.meta.env.VITE_DATADOG_CLIENT_TOKEN,
            clientToken: import.meta.env.VITE_DATADOG_CLIENT_TOKEN,
            applicationId: import.meta.env.VITE_DATADOG_APPLICATION_ID,
            site: import.meta.env.VITE_DATADOG_SITE || 'us1',
            service: 'Askira-Frontend',
            env: import.meta.env.MODE,
        },
        sentry: {
            enabled: !!import.meta.env.VITE_SENTRY_DSN,
            dsn: import.meta.env.VITE_SENTRY_DSN,
            environment: import.meta.env.MODE,
            tracesSampleRate: import.meta.env.MODE === 'production' ? 0.1 : 1.0,
        },
        // Backend API endpoints
        backend: {
            metricsEndpoint: 'core/metrics/',
            alertsEndpoint: null,
            errorsEndpoint: null,
            logsEndpoint: 'core/logs',
        }
    },
    // Alert notification configuration
    alertNotifications: {
        enabled: true,
        throttleInterval: 60000, // 1 minute between similar alerts
        channels: ['console', 'backend'], // 'console', 'backend', 'slack', 'email'
        slackWebhook: import.meta.env.VITE_SLACK_WEBHOOK_URL,
        emailRecipients: import.meta.env.VITE_ALERT_EMAIL_RECIPIENTS?.split(',') || [],
    }
};

/**
 * Initialize APM services
 */
export const initAPM = () => {
    if (!APM_CONFIG.enabled) return;

    // Initialize third-party APM services
    if (APM_CONFIG.services.newRelic.enabled) {
        initNewRelic();
    }

    if (APM_CONFIG.services.datadog.enabled) {
        initDatadogRUM();
    }

    if (APM_CONFIG.services.sentry.enabled) {
        initSentry();
    }

    // Initialize custom monitoring
    initErrorTracking();
    initPerformanceObservers();
    initApiMonitoring();
    initMemoryMonitoring();
    initRouteChangeMonitoring();
    initNetworkMonitoring();
    initUserExperienceMonitoring();

    // Initialize alert system
    initAlertSystem();

    // Log initialization
    console.info('APM initialized:', {
        service: APM_CONFIG.serviceName,
        environment: APM_CONFIG.environment,
        samplingRate: APM_CONFIG.samplingRate,
        enabledServices: Object.entries(APM_CONFIG.services)
            .filter(([_, config]) => config.enabled)
            .map(([name]) => name)
    });
};

/**
 * Initialize Sentry for error tracking and performance monitoring
 */
const initSentry = () => {
    if (typeof window === 'undefined' || !APM_CONFIG.services.sentry.enabled) return;

    try {
        import('@sentry/browser').then(Sentry => {
            Sentry.init({
                dsn: APM_CONFIG.services.sentry.dsn,
                environment: APM_CONFIG.services.sentry.environment,
                tracesSampleRate: APM_CONFIG.services.sentry.tracesSampleRate,
                integrations: [
                    new Sentry.BrowserTracing(),
                    new Sentry.Replay({
                        maskAllText: true,
                        blockAllMedia: true,
                    }),
                ],
                // Performance monitoring
                replaysSessionSampleRate: 0.1,
                replaysOnErrorSampleRate: 1.0,
            });

            // Set user information if available
            const userId = localStorage.getItem('userId');
            if (userId) {
                Sentry.setUser({id: userId});
            }

            console.info('Sentry initialized');
        }).catch(err => {
            console.warn('Failed to initialize Sentry:', err);
        });
    } catch (err) {
        console.warn('Failed to import Sentry:', err);
    }
};

/**
 * Initialize alert system for performance degradation
 */
const initAlertSystem = () => {
    if (!APM_CONFIG.alertNotifications.enabled) return;

    // Create a map to track alert throttling
    window._apmAlertThrottles = new Map();

    // Set up periodic checks for system health
    setInterval(() => {
        checkSystemHealth();
    }, 60000); // Check every minute

    console.info('Alert system initialized');
};

/**
 * Check overall system health
 */
const checkSystemHealth = () => {
    // Check memory usage
    if (performance?.memory) {
        const {jsHeapSizeLimit, usedJSHeapSize} = performance.memory;
        const memoryUsage = usedJSHeapSize / jsHeapSizeLimit;

        if (memoryUsage > APM_CONFIG.alertThresholds.memoryUsage) {
            triggerPerformanceAlert({
                type: 'HIGH_MEMORY_USAGE',
                value: memoryUsage,
                threshold: APM_CONFIG.alertThresholds.memoryUsage,
                usedJSHeapSize,
                jsHeapSizeLimit,
                severity: 'warning'
            });
        }
    }

    // Check error rate
    const errorRate = getErrorRate();
    if (errorRate > APM_CONFIG.alertThresholds.errorRate) {
        triggerPerformanceAlert({
            type: 'HIGH_ERROR_RATE',
            value: errorRate,
            threshold: APM_CONFIG.alertThresholds.errorRate,
            severity: 'error'
        });
    }

    // Check network conditions
    checkNetworkHealth();
};

/**
 * Check network health
 */
const checkNetworkHealth = () => {
    if (!navigator.connection) return;

    const {effectiveType, downlink, rtt} = navigator.connection;

    // Report network conditions
    reportPerformanceMetric({
        name: 'NETWORK_CONDITIONS',
        value: downlink,
        effectiveType,
        rtt,
        rating: effectiveType === '4g' ? 'good' : (effectiveType === '3g' ? 'needs-improvement' : 'poor')
    });

    // Alert on poor network conditions
    if (effectiveType === '2g' || effectiveType === 'slow-2g') {
        triggerPerformanceAlert({
            type: 'POOR_NETWORK_CONDITIONS',
            value: downlink,
            effectiveType,
            rtt,
            severity: 'warning'
        });
    }
};

/**
 * Initialize network monitoring
 */
const initNetworkMonitoring = () => {
    // Monitor network condition changes
    if (navigator.connection) {
        navigator.connection.addEventListener('change', () => {
            const {effectiveType, downlink, rtt, saveData} = navigator.connection;

            reportPerformanceMetric({
                name: 'NETWORK_CHANGE',
                value: downlink,
                effectiveType,
                rtt,
                saveData
            });

            // Check network health on change
            checkNetworkHealth();
        });
    }

    // Initial network check
    checkNetworkHealth();
};

/**
 * Initialize user experience monitoring
 */
const initUserExperienceMonitoring = () => {
    // Track user interactions
    document.addEventListener('click', event => {
        const target = event.target;
        const startTime = performance.now();

        // Wait for next frame to measure response time
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                const responseTime = performance.now() - startTime;

                // Report if response time is high
                if (responseTime > 100) {
                    reportPerformanceMetric({
                        name: 'INTERACTION_DELAY',
                        value: responseTime,
                        elementType: target.tagName,
                        elementId: target.id,
                        elementClass: target.className,
                        rating: responseTime > 300 ? 'poor' : (responseTime > 100 ? 'needs-improvement' : 'good')
                    });

                    // Alert on very slow interactions
                    if (responseTime > 300) {
                        triggerPerformanceAlert({
                            type: 'SLOW_INTERACTION',
                            value: responseTime,
                            threshold: 300,
                            elementType: target.tagName,
                            elementId: target.id,
                            severity: 'warning'
                        });
                    }
                }
            });
        });
    }, {passive: true});

    // Track page visibility changes
    document.addEventListener('visibilitychange', () => {
        reportPerformanceMetric({
            name: 'VISIBILITY_CHANGE',
            value: document.visibilityState === 'visible' ? 1 : 0,
            visibilityState: document.visibilityState
        });
    });
};

/**
 * Initialize New Relic Browser agent
 */
const initNewRelic = () => {
    // Check if New Relic script is already loaded
    if (window.newrelic) {
        console.info('New Relic already initialized');
        return;
    }

    // New Relic initialization would typically be done via their script tag
    // This is just a placeholder for manual initialization if needed
    if (process.env.NEW_RELIC_LICENSE_KEY) {
        console.info('New Relic license key found, would initialize here');
        // Actual initialization would happen via their script
    }
};

/**
 * Initialize Datadog RUM
 */
const initDatadogRUM = () => {
    // Check if Datadog RUM is already loaded
    if (window.DD_RUM) {
        console.info('Datadog RUM already initialized');
        return;
    }

    // Datadog initialization would typically be done via their script tag
    // This is just a placeholder for manual initialization if needed
    if (process.env.DATADOG_CLIENT_TOKEN) {
        console.info('Datadog client token found, would initialize here');
        // Actual initialization would happen via their script
    }
};

/**
 * Initialize custom error tracking
 */
const initErrorTracking = () => {
    // Track unhandled promise rejections
    window.addEventListener('unhandledrejection', (event) => {
        trackError('UNHANDLED_PROMISE_REJECTION', {
            message: event.reason?.message || 'Unknown promise rejection',
            stack: event.reason?.stack,
            timestamp: Date.now()
        });
    });

    // Track JavaScript errors
    window.addEventListener('error', (event) => {
        trackError('JAVASCRIPT_ERROR', {
            message: event.message,
            filename: event.filename,
            lineno: event.lineno,
            colno: event.colno,
            stack: event.error?.stack,
            timestamp: Date.now()
        });
    });

    // Override console.error to track errors
    const originalConsoleError = console.error;
    console.error = (...args) => {
        // Call original console.error
        originalConsoleError.apply(console, args);

        // Track the error
        trackError('CONSOLE_ERROR', {
            message: args.map(arg =>
                typeof arg === 'object' ? JSON.stringify(arg) : String(arg)
            ).join(' '),
            timestamp: Date.now()
        });
    };
};

/**
 * Track an error in APM systems
 *
 * @param {string} errorType - Type of error
 * @param {Object} errorData - Error details
 */
export const trackError = (errorType, errorData) => {
    if (!APM_CONFIG.enabled) return;

    // Sample errors based on sampling rate
    if (Math.random() > APM_CONFIG.samplingRate) return;

    // Track in New Relic if available
    if (window.newrelic) {
        window.newrelic.noticeError(
            new Error(`${errorType}: ${errorData.message}`),
            errorData
        );
    }

    // Track in Datadog if available
    if (window.DD_RUM) {
        window.DD_RUM.addError(
            `${errorType}: ${errorData.message}`,
            errorData
        );
    }

    // Send to backend API
    if (APM_CONFIG.services.backend.errorsEndpoint) {
        sendToBackend(APM_CONFIG.services.backend.errorsEndpoint, {
            type: errorType,
            ...errorData,
            url: window.location.href,
            userAgent: navigator.userAgent
        });
    }

    // Check if error rate exceeds threshold and trigger alert if needed
    checkErrorRateAndAlert();
};

/**
 * Initialize performance observers
 */
const initPerformanceObservers = () => {
    // Most performance observers are already set up in performanceMonitoring.js
    // This function adds additional observers specific to APM needs

    // Resource timing observer for tracking slow resource loads
    if ('PerformanceObserver' in window) {
        const resourceObserver = new PerformanceObserver((entryList) => {
            const entries = entryList.getEntries();

            entries.forEach(entry => {
                // Only track resources that take longer than the threshold
                if (entry.duration > APM_CONFIG.alertThresholds.resourceLoad) {
                    reportPerformanceMetric({
                        name: 'SLOW_RESOURCE',
                        value: entry.duration,
                        url: entry.name,
                        initiatorType: entry.initiatorType,
                        rating: 'poor'
                    });

                    // Trigger alert for slow resources
                    triggerPerformanceAlert({
                        type: 'SLOW_RESOURCE',
                        value: entry.duration,
                        threshold: APM_CONFIG.alertThresholds.resourceLoad,
                        resource: entry.name,
                        initiatorType: entry.initiatorType
                    });
                }
            });
        });

        resourceObserver.observe({type: 'resource', buffered: true});
    }
};

/**
 * Initialize API monitoring
 */
const initApiMonitoring = () => {
    // Monkey patch fetch to monitor API calls
    const originalFetch = window.fetch;
    window.fetch = async (url, options = {}) => {
        const startTime = performance.now();
        let response;
        let error;

        try {
            response = await originalFetch(url, options);
            return response;
        } catch (e) {
            error = e;
            throw e;
        } finally {
            const endTime = performance.now();
            const duration = endTime - startTime;

            // Only track API calls (not asset fetches)
            if (typeof url === 'string' && (url.includes('/api/') || url.startsWith('/api/'))) {
                const status = response?.status;
                const success = response && response.ok;

                // Track API call performance
                reportPerformanceMetric({
                    name: 'API_CALL',
                    value: duration,
                    url: typeof url === 'string' ? url : 'unknown',
                    method: options.method || 'GET',
                    status,
                    success,
                    rating: duration > APM_CONFIG.alertThresholds.apiResponse ? 'poor' : 'good'
                });

                // Track API errors
                if (!success || error) {
                    trackError('API_ERROR', {
                        url: typeof url === 'string' ? url : 'unknown',
                        method: options.method || 'GET',
                        status,
                        duration,
                        error: error?.message || 'API call failed',
                        timestamp: Date.now()
                    });
                }

                // Alert on slow API calls
                if (duration > APM_CONFIG.alertThresholds.apiResponse) {
                    triggerPerformanceAlert({
                        type: 'SLOW_API',
                        value: duration,
                        threshold: APM_CONFIG.alertThresholds.apiResponse,
                        url: typeof url === 'string' ? url : 'unknown',
                        method: options.method || 'GET',
                        status
                    });
                }
            }
        }
    };
};

/**
 * Initialize memory monitoring
 */
const initMemoryMonitoring = () => {
    // Check if performance.memory is available (Chrome only)
    if (performance?.memory) {
        // Monitor memory usage periodically
        setInterval(() => {
            const {jsHeapSizeLimit, totalJSHeapSize, usedJSHeapSize} = performance.memory;
            const memoryUsage = usedJSHeapSize / jsHeapSizeLimit;

            reportPerformanceMetric({
                name: 'MEMORY_USAGE',
                value: memoryUsage,
                usedJSHeapSize,
                totalJSHeapSize,
                jsHeapSizeLimit,
                rating: memoryUsage > APM_CONFIG.alertThresholds.memoryUsage ? 'poor' : 'good'
            });

            // Alert on high memory usage
            if (memoryUsage > APM_CONFIG.alertThresholds.memoryUsage) {
                triggerPerformanceAlert({
                    type: 'HIGH_MEMORY_USAGE',
                    value: memoryUsage,
                    threshold: APM_CONFIG.alertThresholds.memoryUsage,
                    usedJSHeapSize,
                    totalJSHeapSize,
                    jsHeapSizeLimit
                });
            }
        }, 30000); // Check every 30 seconds
    }
};

/**
 * Initialize route change monitoring
 */
const initRouteChangeMonitoring = () => {
    // This is already handled in performanceMonitoring.js
    // We're just adding additional alerting here

    // Track route changes by listening to history API
    const originalPushState = history.pushState;
    history.pushState = function () {
        const lastNavigationStart = performance.now();
        originalPushState.apply(this, arguments);

        // Use requestAnimationFrame to detect when the DOM has updated
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                const routeChangeTime = performance.now() - lastNavigationStart;

                // Alert on slow route changes
                if (routeChangeTime > APM_CONFIG.alertThresholds.routeChange) {
                    triggerPerformanceAlert({
                        type: 'SLOW_ROUTE_CHANGE',
                        value: routeChangeTime,
                        threshold: APM_CONFIG.alertThresholds.routeChange,
                        from: document.referrer,
                        to: window.location.href
                    });
                }
            });
        });
    };
};

/**
 * Trigger a performance alert
 *
 * @param {Object} alertData - Alert details
 */
export const triggerPerformanceAlert = (alertData) => {
    if (!APM_CONFIG.enabled) return;

    // Sample alerts based on sampling rate
    if (Math.random() > APM_CONFIG.samplingRate) return;

    console.warn(`Performance Alert: ${alertData.type}`, alertData);

    // Send to backend alert endpoint
    if (APM_CONFIG.services.backend.alertsEndpoint) {
        sendToBackend(APM_CONFIG.services.backend.alertsEndpoint, {
            type: 'performance',
            metric: alertData.name,
            value: alertData.value,
            rating: alertData.rating,
            timestamp: Date.now(),
            url: window.location.href,
            userAgent: navigator.userAgent,
            // Include additional context that might help diagnose the issue
            viewport: {
              width: window.innerWidth,
              height: window.innerHeight
            },
            connection: (navigator.connection && typeof navigator.connection === 'object') ? {
              effectiveType: navigator.connection.effectiveType,
              downlink: navigator.connection.downlink,
              rtt: navigator.connection.rtt
            } : null,
            memory: (typeof performance !== 'undefined' && performance.memory && typeof performance.memory === 'object') ? {
              jsHeapSizeLimit: performance.memory.jsHeapSizeLimit,
              totalJSHeapSize: performance.memory.totalJSHeapSize,
              usedJSHeapSize: performance.memory.usedJSHeapSize
            } : null
        });
    }

    // Send to APM services
    if (window.newrelic) {
        window.newrelic.addPageAction('performance_alert', alertData);
    }

    if (window.DD_RUM) {
        window.DD_RUM.addAction('performance_alert', alertData);
    }
};

/**
 * Get the current error rate
 * @returns {number} The current error rate
 */
const getErrorRate = () => {
    const now = Date.now();
    const windowStart = now - 300000; // 5 minute window

    // Get stored errors
    const storedErrors = JSON.parse(sessionStorage.getItem('apm_errors') || '[]');

    // Filter to recent errors
    const recentErrors = storedErrors.filter(error => error.timestamp > windowStart);

    // Get page view count from sessionStorage
    const pageViews = parseInt(sessionStorage.getItem('apm_page_views') || '1', 10);

    // Calculate error rate
    return recentErrors.length / pageViews;
};

/**
 * Check error rate and trigger alert if needed
 */
const checkErrorRateAndAlert = () => {
    // This would typically be implemented with a sliding window
    // For simplicity, we're just using a basic implementation here

    // Get error count from sessionStorage
    const now = Date.now();
    const windowStart = now - 300000; // 5 minute window

    // Get stored errors
    const storedErrors = JSON.parse(sessionStorage.getItem('apm_errors') || '[]');

    // Filter to recent errors and store back
    const recentErrors = storedErrors
        .filter(error => error.timestamp > windowStart)
        .concat([{timestamp: now}]);

    sessionStorage.setItem('apm_errors', JSON.stringify(recentErrors));

    // Get page view count from sessionStorage
    const pageViews = parseInt(sessionStorage.getItem('apm_page_views') || '1', 10);

    // Calculate error rate
    const errorRate = recentErrors.length / pageViews;

    // Alert if error rate exceeds threshold
    if (errorRate > APM_CONFIG.alertThresholds.errorRate) {
        triggerPerformanceAlert({
            type: 'HIGH_ERROR_RATE',
            value: errorRate,
            threshold: APM_CONFIG.alertThresholds.errorRate,
            errorCount: recentErrors.length,
            pageViews
        });
    }
};

/**
 * Send data to backend API
 *
 * @param {string} endpoint - API endpoint
 * @param {Object} data - Data to send
 */
const sendToBackend = (endpoint, data) => {
    // Use Beacon API for metrics to avoid blocking the main thread
    if (navigator.sendBeacon) {
        navigator.sendBeacon(
            endpoint,
            JSON.stringify(data)
        );
    } else {
        // Fallback to fetch for browsers that don't support Beacon
        fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
            // Use keepalive to ensure the request completes even if the page unloads
            keepalive: true
        }).catch(err => {
            console.error('Error sending data to backend:', err);
        });
    }
};

/**
 * Create a performance testing suite
 * This can be used to run performance tests in development or CI environments
 */
export const createPerformanceTestSuite = () => {
    return {
        /**
         * Run a performance test
         *
         * @param {string} testName - Name of the test
         * @param {Function} testFn - Function to test
         * @param {Object} options - Test options
         * @returns {Object} - Test results
         */
        runTest: (testName, testFn, options = {}) => {
            const {
                iterations = 5,
                warmupRuns = 2,
                timeout = 10000
            } = options;

            console.info(`Running performance test: ${testName}`);

            // Warm up runs
            for (let i = 0; i < warmupRuns; i++) {
                testFn();
            }

            // Actual test runs
            const results = [];
            for (let i = 0; i < iterations; i++) {
                const start = performance.now();
                testFn();
                const end = performance.now();
                results.push(end - start);
            }

            // Calculate statistics
            const avg = results.reduce((sum, time) => sum + time, 0) / results.length;
            const min = Math.min(...results);
            const max = Math.max(...results);
            const median = results.sort()[Math.floor(results.length / 2)];

            const testResult = {
                testName,
                iterations,
                average: avg,
                median,
                min,
                max,
                results
            };

            console.info(`Performance test results for ${testName}:`, testResult);

            return testResult;
        },

        /**
         * Run a suite of performance tests
         *
         * @param {Array} tests - Array of test configurations
         * @returns {Object} - Suite results
         */
        runSuite: function (tests) {
            console.info(`Running performance test suite with ${tests.length} tests`);

            const suiteResults = tests.map(test => {
                return {
                    ...test,
                    result: this.runTest(test.name, test.fn, test.options)
                };
            });

            console.info('Performance test suite complete:', suiteResults);

            return {
                tests: suiteResults,
                timestamp: Date.now()
            };
        }
    };
};

// Export a global function for reporting performance errors 
window.reportPerformanceError = (errorType, errorData) => {
    trackError(`PERFORMANCE_${errorType}`, errorData);
};

// Increment page view counter for error rate calculation
(() => {
    const pageViews = parseInt(sessionStorage.getItem('apm_page_views') || '0', 10);
    sessionStorage.setItem('apm_page_views', String(pageViews + 1));
})();