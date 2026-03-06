import React from 'react';
import PropTypes from 'prop-types';

/**
 * Component to display loading state for individual operations
 * Can be used as a wrapper around buttons or other interactive elements
 */
const LoadingState = ({
  isLoading,
  children,
  loadingText = 'Loading...',
  loadingComponent,
  disabled = false,
  className = '',
  spinnerSize = 'small', // small, medium, large
  spinnerColor = 'currentColor',
  inline = false,
}) => {
  // Spinner sizes
  const spinnerSizes = {
    small: 'w-4 h-4',
    medium: 'w-6 h-6',
    large: 'w-8 h-8',
  };

  // Default spinner component
  const DefaultSpinner = () => (
    <svg
      className={`animate-spin ${spinnerSizes[spinnerSize] || spinnerSizes.small}`}
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
      aria-hidden="true"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke={spinnerColor}
        strokeWidth="4"
      ></circle>
      <path
        className="opacity-75"
        fill={spinnerColor}
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      ></path>
    </svg>
  );

  // If not loading, just render children
  if (!isLoading) {
    return React.Children.map(children, (child) => {
      // If child is a valid React element, add disabled prop
      if (React.isValidElement(child)) {
        return React.cloneElement(child, {
          disabled: disabled || child.props.disabled,
        });
      }
      return child;
    });
  }

  // If inline, render spinner next to children
  if (inline) {
    return (
      <div className={`inline-flex items-center ${className}`} aria-busy="true">
        {loadingComponent || <DefaultSpinner />}
        <span className="ml-2">{loadingText}</span>
      </div>
    );
  }

  // If loading, render spinner or custom loading component
  return (
    <div
      className={`flex items-center justify-center ${className}`}
      aria-busy="true"
      role="status"
    >
      {loadingComponent || <DefaultSpinner />}
      {loadingText && <span className="ml-2">{loadingText}</span>}
    </div>
  );
};

LoadingState.propTypes = {
  isLoading: PropTypes.bool.isRequired,
  children: PropTypes.node,
  loadingText: PropTypes.string,
  loadingComponent: PropTypes.node,
  disabled: PropTypes.bool,
  className: PropTypes.string,
  spinnerSize: PropTypes.oneOf(['small', 'medium', 'large']),
  spinnerColor: PropTypes.string,
  inline: PropTypes.bool,
};

export default LoadingState;