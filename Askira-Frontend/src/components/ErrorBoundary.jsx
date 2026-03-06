import React, { Component } from 'react';
import PropTypes from 'prop-types';

/**
 * Error Boundary component to catch JavaScript errors anywhere in the child component tree
 * and display a fallback UI instead of crashing the whole app
 */
class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { 
      hasError: false,
      error: null,
      errorInfo: null
    };
  }

  static getDerivedStateFromError(error) {
    // Update state so the next render will show the fallback UI
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    // You can log the error to an error reporting service
    console.error('Error caught by ErrorBoundary:', error, errorInfo);
    this.setState({ errorInfo });
    
    // Call onError prop if provided
    if (this.props.onError) {
      this.props.onError(error, errorInfo);
    }
  }

  render() {
    const { hasError, error, errorInfo } = this.state;
    const { 
      fallback,
      fallbackRender,
      FallbackComponent,
      resetKeys = [],
      onReset,
      children 
    } = this.props;

    // Reset error state if resetKeys change
    React.useEffect(() => {
      if (hasError) {
        this.setState({
          hasError: false,
          error: null,
          errorInfo: null
        });
        
        if (onReset) {
          onReset();
        }
      }
    }, resetKeys);

    // If there's an error, render the fallback UI
    if (hasError) {
      // Priority: fallbackRender function > FallbackComponent > fallback element
      if (fallbackRender) {
        return fallbackRender({ error, errorInfo, resetErrorBoundary: this.resetErrorBoundary });
      }
      
      if (FallbackComponent) {
        return <FallbackComponent error={error} errorInfo={errorInfo} resetErrorBoundary={this.resetErrorBoundary} />;
      }
      
      if (fallback) {
        return fallback;
      }
      
      // Default fallback UI
      return (
        <div className="p-4 border border-red-500 rounded bg-red-50 text-red-700">
          <h2 className="text-lg font-bold mb-2">Something went wrong</h2>
          <details className="whitespace-pre-wrap">
            <summary>Show details</summary>
            <p className="mt-2">{error && error.toString()}</p>
            <p className="mt-2 text-sm text-gray-600">
              {errorInfo && errorInfo.componentStack}
            </p>
          </details>
          {onReset && (
            <button
              className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
              onClick={this.resetErrorBoundary}
            >
              Try again
            </button>
          )}
        </div>
      );
    }

    // If there's no error, render children normally
    return children;
  }

  resetErrorBoundary = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null
    });
    
    if (this.props.onReset) {
      this.props.onReset();
    }
  };
}

ErrorBoundary.propTypes = {
  children: PropTypes.node.isRequired,
  fallback: PropTypes.node,
  fallbackRender: PropTypes.func,
  FallbackComponent: PropTypes.elementType,
  onError: PropTypes.func,
  onReset: PropTypes.func,
  resetKeys: PropTypes.array
};

export default ErrorBoundary;