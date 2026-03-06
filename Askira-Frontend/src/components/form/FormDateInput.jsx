import React, { memo } from 'react';
import PropTypes from 'prop-types';

/**
 * Reusable form date input component with validation and accessibility features
 * Optimized with React.memo to prevent unnecessary re-renders
 */
const FormDateInput = memo(({
  name,
  value,
  onChange,
  onBlur,
  label,
  error,
  required = false,
  min,
  max,
  className = '',
  disabled = false,
  hint,
  ...props
}) => {
  const inputClasses = `w-full border p-2 rounded ${
    error ? 'border-red-500' : 'border-gray-300'
  } ${disabled ? 'bg-gray-100' : ''} ${className}`;

  // Generate unique IDs for accessibility
  const inputId = `date-${name}`;
  const errorId = error ? `${inputId}-error` : undefined;
  const hintId = hint ? `${inputId}-hint` : undefined;
  
  // Combine aria-describedby values
  const ariaDescribedBy = [errorId, hintId].filter(Boolean).join(' ') || undefined;

  return (
    <div className="mb-4">
      {label && (
        <label htmlFor={inputId} className="block text-gray-700 font-medium mb-1">
          {label} {required && <span className="text-red-500" aria-hidden="true">*</span>}
          {required && <span className="sr-only">(required)</span>}
        </label>
      )}
      <input
        id={inputId}
        type="date"
        name={name}
        value={value}
        onChange={onChange}
        onBlur={onBlur}
        required={required}
        min={min}
        max={max}
        className={inputClasses}
        disabled={disabled}
        aria-invalid={error ? 'true' : 'false'}
        aria-required={required}
        aria-describedby={ariaDescribedBy}
        {...props}
      />
      {error && (
        <div 
          id={errorId}
          className="text-red-500 text-sm mt-1" 
          role="alert"
        >
          {error}
        </div>
      )}
      {hint && (
        <div 
          id={hintId}
          className="text-gray-500 text-sm mt-1"
        >
          {hint}
        </div>
      )}
    </div>
  );
});

FormDateInput.propTypes = {
  name: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func,
  label: PropTypes.string,
  error: PropTypes.oneOfType([PropTypes.string, PropTypes.array]),
  required: PropTypes.bool,
  min: PropTypes.string,
  max: PropTypes.string,
  className: PropTypes.string,
  disabled: PropTypes.bool,
  hint: PropTypes.string
};

// Add display name for debugging
FormDateInput.displayName = 'FormDateInput';

export default FormDateInput;