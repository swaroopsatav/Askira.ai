import React from 'react';

function FormInput({
  label,
  name,
  type = 'text',
  value,
  onChange,
  error,
  required = false,
  placeholder = '',
  className = '',
  autoComplete = 'on',
  ...rest
}) {
  return (
    <div className="mb-4 p-3">
      {label && (
        <label htmlFor={name} className="block text-gray-700 font-semibold mb-1">
          {label} {required && <span className="text-red-500">*</span>}
        </label>
      )}
      <input
        id={name}
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        className={`w-full px-4 py-2 rounded-lg border transition focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-blue-50 hover:bg-white text-gray-900 placeholder-gray-400 ${
          error ? 'border-red-500 focus:ring-red-500 focus:border-red-500' : 'border-gray-300'
        } ${className}`}
        required={required}
        autoComplete={autoComplete}
        aria-invalid={!!error}
        aria-describedby={error ? `${name}-error` : undefined}
        {...rest}
      />
      {error && <p id={`${name}-error`} className="mt-1 text-red-500 text-xs font-medium">{error}</p>}
    </div>
  );
}

export default FormInput;
