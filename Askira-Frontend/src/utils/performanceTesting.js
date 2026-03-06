// Performance Testing Utility
// This file provides utilities for performance testing

import { reportPerformanceMetric } from './performanceMonitoring';

/**
 * Performance Testing Configuration
 */
const TESTING_CONFIG = {
  // Default test options
  defaultOptions: {
    iterations: 5,
    warmupRuns: 2,
    timeout: 10000,
    reportResults: true,
    saveResults: true
  },
  // Storage key for test results
  storageKey: 'performance_test_results',
  // Maximum number of test results to store
  maxStoredResults: 20
};

/**
 * Create a performance testing suite
 * 
 * @returns {Object} - Performance testing suite
 */
export const createPerformanceTestSuite = () => {
  /**
   * Run a single performance test
   * 
   * @param {string} testName - Name of the test
   * @param {Function} testFn - Function to test
   * @param {Object} options - Test options
   * @returns {Object} - Test results
   */
  const runTest = (testName, testFn, options = {}) => {
    const {
      iterations = TESTING_CONFIG.defaultOptions.iterations,
      warmupRuns = TESTING_CONFIG.defaultOptions.warmupRuns,
      timeout = TESTING_CONFIG.defaultOptions.timeout,
      reportResults = TESTING_CONFIG.defaultOptions.reportResults,
      saveResults = TESTING_CONFIG.defaultOptions.saveResults
    } = options;
    
    console.info(`Running performance test: ${testName}`);
    
    // Warm up runs
    for (let i = 0; i < warmupRuns; i++) {
      testFn();
    }
    
    // Actual test runs with timeout protection
    const results = [];
    for (let i = 0; i < iterations; i++) {
      // Use Promise with timeout to prevent long-running tests
      const runWithTimeout = () => {
        return new Promise((resolve, reject) => {
          const timeoutId = setTimeout(() => {
            reject(new Error(`Test timed out after ${timeout}ms`));
          }, timeout);
          
          try {
            const start = performance.now();
            const result = testFn();
            
            // Handle if the test function returns a promise
            if (result instanceof Promise) {
              result
                .then(() => {
                  const end = performance.now();
                  clearTimeout(timeoutId);
                  resolve(end - start);
                })
                .catch(error => {
                  clearTimeout(timeoutId);
                  reject(error);
                });
            } else {
              const end = performance.now();
              clearTimeout(timeoutId);
              resolve(end - start);
            }
          } catch (error) {
            clearTimeout(timeoutId);
            reject(error);
          }
        });
      };
      
      try {
        // Run the test with timeout protection
        const duration = runWithTimeout();
        results.push(duration);
      } catch (error) {
        console.error(`Error in test run ${i + 1} for ${testName}:`, error);
        results.push(null); // Mark failed runs
      }
    }
    
    // Filter out failed runs
    const validResults = results.filter(r => r !== null);
    
    // Calculate statistics
    const avg = validResults.length > 0 
      ? validResults.reduce((sum, time) => sum + time, 0) / validResults.length 
      : null;
    const min = validResults.length > 0 ? Math.min(...validResults) : null;
    const max = validResults.length > 0 ? Math.max(...validResults) : null;
    
    // Calculate median
    let median = null;
    if (validResults.length > 0) {
      const sorted = [...validResults].sort((a, b) => a - b);
      const mid = Math.floor(sorted.length / 2);
      median = sorted.length % 2 === 0
        ? (sorted[mid - 1] + sorted[mid]) / 2
        : sorted[mid];
    }
    
    // Calculate standard deviation
    let stdDev = null;
    if (validResults.length > 1) {
      const variance = validResults.reduce((sum, time) => sum + Math.pow(time - avg, 2), 0) / validResults.length;
      stdDev = Math.sqrt(variance);
    }
    
    const testResult = {
      testName,
      iterations,
      completedIterations: validResults.length,
      average: avg,
      median,
      min,
      max,
      stdDev,
      results: validResults,
      timestamp: Date.now(),
      userAgent: navigator.userAgent,
      networkType: navigator.connection ? navigator.connection.effectiveType : 'unknown'
    };
    
    console.info(`Performance test results for ${testName}:`, testResult);
    
    // Report results to performance monitoring
    if (reportResults && window.reportPerformanceMetric) {
      reportPerformanceMetric({
        name: 'PERFORMANCE_TEST',
        value: avg,
        testName,
        median,
        min,
        max,
        stdDev,
        iterations: validResults.length
      });
    }
    
    // Save results to localStorage
    if (saveResults) {
      saveTestResult(testResult);
    }
    
    return testResult;
  };
  
  /**
   * Run a suite of performance tests
   * 
   * @param {Array} tests - Array of test configurations
   * @param {Object} options - Suite options
   * @returns {Object} - Suite results
   */
  const runSuite = (tests, options = {}) => {
    console.info(`Running performance test suite with ${tests.length} tests`);
    
    const startTime = performance.now();
    const suiteResults = [];
    
    // Run tests sequentially to avoid interference
    const runTestsSequentially = async () => {
      for (const test of tests) {
        try {
          const result = await runTest(test.name, test.fn, { ...options, ...test.options });
          suiteResults.push({
            ...test,
            result
          });
        } catch (error) {
          console.error(`Error running test ${test.name}:`, error);
          suiteResults.push({
            ...test,
            result: { error: error.message }
          });
        }
      }
      
      const endTime = performance.now();
      const totalDuration = endTime - startTime;
      
      const suiteResult = {
        tests: suiteResults,
        totalDuration,
        timestamp: Date.now()
      };
      
      console.info('Performance test suite complete:', suiteResult);
      
      // Report suite results
      if (options.reportResults !== false && window.reportPerformanceMetric) {
        reportPerformanceMetric({
          name: 'PERFORMANCE_TEST_SUITE',
          value: totalDuration,
          testCount: tests.length,
          completedTests: suiteResults.filter(t => !t.result.error).length
        });
      }
      
      return suiteResult;
    };
    
    return runTestsSequentially();
  };
  
  /**
   * Compare test results with previous runs
   * 
   * @param {string} testName - Name of the test to compare
   * @param {number} currentValue - Current test result value
   * @param {Object} options - Comparison options
   * @returns {Object} - Comparison results
   */
  const compareWithBaseline = (testName, currentValue, options = {}) => {
    const {
      metric = 'average',
      threshold = 0.2, // 20% degradation threshold
      baselineCount = 3 // Number of previous results to use as baseline
    } = options;
    
    // Get previous test results
    const previousResults = getTestResults(testName, baselineCount);
    
    if (previousResults.length === 0) {
      return {
        testName,
        currentValue,
        hasBaseline: false,
        message: 'No baseline available for comparison'
      };
    }
    
    // Calculate baseline value (average of previous results)
    const baselineValues = previousResults.map(result => result[metric]);
    const baselineAvg = baselineValues.reduce((sum, val) => sum + val, 0) / baselineValues.length;
    
    // Calculate percent change
    const percentChange = (currentValue - baselineAvg) / baselineAvg;
    
    // Determine if performance has degraded
    const hasDegraded = percentChange > threshold;
    
    return {
      testName,
      currentValue,
      baselineValue: baselineAvg,
      percentChange,
      hasDegraded,
      threshold,
      message: hasDegraded 
        ? `Performance degraded by ${(percentChange * 100).toFixed(2)}% (threshold: ${threshold * 100}%)`
        : `Performance within acceptable range (${(percentChange * 100).toFixed(2)}% change)`
    };
  };
  
  /**
   * Save test result to localStorage
   * 
   * @param {Object} testResult - Test result to save
   */
  const saveTestResult = (testResult) => {
    try {
      // Get existing results
      const existingResults = JSON.parse(localStorage.getItem(TESTING_CONFIG.storageKey) || '{}');
      
      // Get results for this test
      const testResults = existingResults[testResult.testName] || [];
      
      // Add new result
      testResults.push({
        timestamp: testResult.timestamp,
        average: testResult.average,
        median: testResult.median,
        min: testResult.min,
        max: testResult.max,
        stdDev: testResult.stdDev,
        networkType: testResult.networkType
      });
      
      // Keep only the most recent results
      if (testResults.length > TESTING_CONFIG.maxStoredResults) {
        testResults.splice(0, testResults.length - TESTING_CONFIG.maxStoredResults);
      }
      
      // Update results
      existingResults[testResult.testName] = testResults;
      
      // Save back to localStorage
      localStorage.setItem(TESTING_CONFIG.storageKey, JSON.stringify(existingResults));
    } catch (error) {
      console.warn('Failed to save test results to localStorage:', error);
    }
  };
  
  /**
   * Get previous test results
   * 
   * @param {string} testName - Name of the test
   * @param {number} limit - Maximum number of results to return
   * @returns {Array} - Previous test results
   */
  const getTestResults = (testName, limit = 10) => {
    try {
      // Get existing results
      const existingResults = JSON.parse(localStorage.getItem(TESTING_CONFIG.storageKey) || '{}');
      
      // Get results for this test
      const testResults = existingResults[testName] || [];
      
      // Return the most recent results
      return testResults.slice(-limit);
    } catch (error) {
      console.warn('Failed to get test results from localStorage:', error);
      return [];
    }
  };
  
  /**
   * Clear test results
   * 
   * @param {string} testName - Name of the test (optional, if not provided all results will be cleared)
   */
  const clearTestResults = (testName) => {
    try {
      if (testName) {
        // Clear results for a specific test
        const existingResults = JSON.parse(localStorage.getItem(TESTING_CONFIG.storageKey) || '{}');
        delete existingResults[testName];
        localStorage.setItem(TESTING_CONFIG.storageKey, JSON.stringify(existingResults));
      } else {
        // Clear all results
        localStorage.removeItem(TESTING_CONFIG.storageKey);
      }
    } catch (error) {
      console.warn('Failed to clear test results from localStorage:', error);
    }
  };
  
  // Return the test suite API
  return {
    runTest,
    runSuite,
    compareWithBaseline,
    getTestResults,
    clearTestResults
  };
};

/**
 * Create a default performance test suite
 */
export const performanceTestSuite = createPerformanceTestSuite();

/**
 * Measure component render time
 * 
 * @param {string} componentName - Name of the component
 * @param {Function} renderFn - Render function
 * @returns {Object} - Render result and timing
 */
export const measureComponentRender = (componentName, renderFn) => {
  const startTime = performance.now();
  let result;
  
  try {
    result = renderFn();
  } finally {
    const endTime = performance.now();
    const renderTime = endTime - startTime;
    
    // Report render time
    if (window.reportPerformanceMetric) {
      reportPerformanceMetric({
        name: 'COMPONENT_RENDER',
        value: renderTime,
        component: componentName
      });
    }
    
    console.debug(`Component ${componentName} rendered in ${renderTime.toFixed(2)}ms`);
  }
  
  return {
    result,
    renderTime: performance.now() - startTime
  };
};

/**
 * Create predefined performance tests for common scenarios
 */
export const createStandardTests = () => {
  return {
    // Test DOM operations
    domOperations: () => {
      return performanceTestSuite.runTest('DOM Operations', () => {
        const container = document.createElement('div');
        document.body.appendChild(container);
        
        for (let i = 0; i < 1000; i++) {
          const element = document.createElement('span');
          element.textContent = `Item ${i}`;
          container.appendChild(element);
        }
        
        const elements = container.querySelectorAll('span');
        elements.forEach(el => {
          el.classList.add('test-class');
        });
        
        document.body.removeChild(container);
      });
    },
    
    // Test array operations
    arrayOperations: () => {
      return performanceTestSuite.runTest('Array Operations', () => {
        const array = Array.from({ length: 10000 }, (_, i) => i);
        
        // Map
        const mapped = array.map(x => x * 2);
        
        // Filter
        const filtered = mapped.filter(x => x % 3 === 0);
        
        // Reduce
        const sum = filtered.reduce((acc, val) => acc + val, 0);
        
        return sum;
      });
    },
    
    // Test JSON operations
    jsonOperations: () => {
      return performanceTestSuite.runTest('JSON Operations', () => {
        const data = Array.from({ length: 1000 }, (_, i) => ({
          id: i,
          name: `Item ${i}`,
          value: Math.random() * 1000,
          active: i % 2 === 0,
          tags: Array.from({ length: 5 }, (_, j) => `tag-${j}`)
        }));
        
        const json = JSON.stringify(data);
        const parsed = JSON.parse(json);
        
        return parsed.length;
      });
    }
  };
};

// Export standard tests
export const standardTests = createStandardTests();