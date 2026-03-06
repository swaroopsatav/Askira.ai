import React, { memo } from 'react';
import PropTypes from 'prop-types';

/**
 * Reusable form select component with validation and accessibility features
 * Optimized with React.memo to prevent unnecessary re-renders
 */
const FormSelect = memo(({
  name,
  value,
  onChange,
  onBlur,
  options,
  label,
  error,
  required = false,
  className = '',
  disabled = false,
  hint,
  placeholder,
  ...props
}) => {
  const selectClasses = `w-full border p-2 rounded ${
    error ? 'border-red-500' : 'border-gray-300'
  } ${disabled ? 'bg-gray-100' : ''} ${className}`;

  // Generate unique IDs for accessibility
  const selectId = `select-${name}`;
  const errorId = error ? `${selectId}-error` : undefined;
  const hintId = hint ? `${selectId}-hint` : undefined;
  
  // Combine aria-describedby values
  const ariaDescribedBy = [errorId, hintId].filter(Boolean).join(' ') || undefined;

  return (
    <div className="mb-4">
      {label && (
        <label htmlFor={selectId} className="block text-gray-700 font-medium mb-1">
          {label} {required && <span className="text-red-500" aria-hidden="true">*</span>}
          {required && <span className="sr-only">(required)</span>}
        </label>
      )}
      <select
        id={selectId}
        name={name}
        value={value}
        onChange={onChange}
        onBlur={onBlur}
        className={selectClasses}
        required={required}
        disabled={disabled}
        aria-invalid={error ? 'true' : 'false'}
        aria-required={required}
        aria-describedby={ariaDescribedBy}
        {...props}
      >
        {placeholder && (
          <option value="" disabled>
            {placeholder}
          </option>
        )}
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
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

FormSelect.propTypes = {
  name: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func,
  options: PropTypes.arrayOf(
    PropTypes.shape({
      value: PropTypes.string.isRequired,
      label: PropTypes.string.isRequired,
    })
  ).isRequired,
  label: PropTypes.string,
  error: PropTypes.oneOfType([PropTypes.string, PropTypes.array]),
  required: PropTypes.bool,
  className: PropTypes.string,
  disabled: PropTypes.bool,
  hint: PropTypes.string,
  placeholder: PropTypes.string
};

// Add display name for debugging
FormSelect.displayName = 'FormSelect';

export default FormSelect;