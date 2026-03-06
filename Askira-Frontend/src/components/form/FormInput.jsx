import React, { memo } from 'react';
import PropTypes from 'prop-types';

/**
 * Reusable form input component with validation and accessibility features
 * Optimized with React.memo to prevent unnecessary re-renders
 */
const FormInput = memo(({
  type = 'text',
  name,
  value,
  onChange,
  onBlur,
  placeholder,
  label,
  error,
  required = false,
  min,
  max,
  className = '',
  disabled = false,
  autoComplete,
  hint,
  ...props
}) => {
  const inputClasses = `w-full border p-2 rounded ${
    error ? 'border-red-500' : 'border-gray-300'
  } ${disabled ? 'bg-gray-100' : ''} ${className}`;

  // Generate unique IDs for accessibility
  const inputId = `input-${name}`;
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
        type={type}
        name={name}
        value={value}
        onChange={onChange}
        onBlur={onBlur}
        placeholder={placeholder}
        required={required}
        min={min}
        max={max}
        className={inputClasses}
        disabled={disabled}
        autoComplete={autoComplete}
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

FormInput.propTypes = {
  type: PropTypes.string,
  name: PropTypes.string.isRequired,
  value: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func,
  placeholder: PropTypes.string,
  label: PropTypes.string,
  error: PropTypes.oneOfType([PropTypes.string, PropTypes.array]),
  required: PropTypes.bool,
  min: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
  max: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
  className: PropTypes.string,
  disabled: PropTypes.bool,
  autoComplete: PropTypes.string,
  hint: PropTypes.string
};

// Add display name for debugging
FormInput.displayName = 'FormInput';

export default FormInput;