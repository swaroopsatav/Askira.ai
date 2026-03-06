// Form validation utility functions

// Validate email format
export const isValidEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

// Validate password strength
export const validatePassword = (password) => {
  const errors = [];

  if (!password) {
    errors.push('Password is required');
    return errors;
  }

  if (password.length < 10) {
    errors.push('Password must be at least 10 characters long');
  }
  if (!/[A-Z]/.test(password)) {
    errors.push('Password must contain at least one uppercase letter');
  }
  if (!/[a-z]/.test(password)) {
    errors.push('Password must contain at least one lowercase letter');
  }
  if (!/[0-9]/.test(password)) {
    errors.push('Password must contain at least one number');
  }
  if (!/[^A-Za-z0-9]/.test(password)) {
    errors.push('Password must contain at least one special character');
  }

  return errors;
};

// Validate username
export const validateUsername = (username) => {
  const errors = [];

  if (!username) {
    errors.push('Username is required');
    return errors;
  }

  if (username.length < 3) {
    errors.push('Username must be at least 3 characters long');
  }
  if (username.length > 30) {
    errors.push('Username must be less than 30 characters long');
  }
  if (!/^[a-zA-Z0-9_]+$/.test(username)) {
    errors.push('Username can only contain letters, numbers, and underscores');
  }

  return errors;
};

// Validate date
export const validateDate = (date) => {
  if (!date) return 'Date is required';

  const dateObj = new Date(date);
  if (isNaN(dateObj.getTime())) return 'Invalid date format';

  return null;
};

// Validate date range
export const validateDateRange = (startDate, endDate, options = {}) => {
  const { 
    maxRange, // Maximum range in days
    minRange, // Minimum range in days
    allowPastDates = true, // Whether to allow dates in the past
    allowFutureDates = true, // Whether to allow dates in the future
  } = options;

  const startError = validateDate(startDate);
  if (startError) return { startDate: startError };

  const endError = validateDate(endDate);
  if (endError) return { endDate: endError };

  const start = new Date(startDate);
  const end = new Date(endDate);
  const today = new Date();
  today.setHours(0, 0, 0, 0); // Reset time to start of day

  // Check if dates are in the past when not allowed
  if (!allowPastDates) {
    if (start < today) {
      return { startDate: 'Start date cannot be in the past' };
    }
    if (end < today) {
      return { endDate: 'End date cannot be in the past' };
    }
  }

  // Check if dates are in the future when not allowed
  if (!allowFutureDates) {
    if (start > today) {
      return { startDate: 'Start date cannot be in the future' };
    }
    if (end > today) {
      return { endDate: 'End date cannot be in the future' };
    }
  }

  // Check if end date is after start date
  if (end < start) {
    return { endDate: 'End date must be after start date' };
  }

  // Check maximum range
  if (maxRange) {
    const diffTime = Math.abs(end - start);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    if (diffDays > maxRange) {
      return { endDate: `Date range cannot exceed ${maxRange} days` };
    }
  }

  // Check minimum range
  if (minRange) {
    const diffTime = Math.abs(end - start);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    if (diffDays < minRange) {
      return { endDate: `Date range must be at least ${minRange} days` };
    }
  }

  return null;
};

// Validate number
export const validateNumber = (value, options = {}) => {
  const { min, max, required = false } = options;

  if (!value && required) return 'This field is required';
  if (!value && !required) return null;

  const num = Number(value);

  if (isNaN(num)) return 'Please enter a valid number';
  if (min !== undefined && num < min) return `Value must be at least ${min}`;
  if (max !== undefined && num > max) return `Value must be at most ${max}`;

  return null;
};

// Validate text
export const validateText = (value, options = {}) => {
  const { minLength, maxLength, required = false } = options;

  if (!value && required) return 'This field is required';
  if (!value && !required) return null;

  if (minLength !== undefined && value.length < minLength) 
    return `Must be at least ${minLength} characters`;
  if (maxLength !== undefined && value.length > maxLength) 
    return `Must be at most ${maxLength} characters`;

  return null;
};

// Validate form fields
export const validateForm = (formData, fields) => {
  if (!Array.isArray(fields)) fields = [];
  const errors = {};
  let isValid = true;

  fields.forEach(field => {
    const { name, type, required, min, max, minLength, maxLength, validate } = field;
    const value = formData[name];
    let fieldError = null;

    // Use custom validation function if provided
    if (validate) {
      fieldError = validate(value, formData);
      if (fieldError) {
        errors[name] = fieldError;
        isValid = false;
        return;
      }
    }

    // Check required fields
    if (required && (!value || String(value).trim() === '')) {
      errors[name] = `${name.charAt(0).toUpperCase() + name.slice(1)} is required`;
      isValid = false;
      return;
    }

    // Skip validation if field is empty and not required
    if (!value && !required) {
      return;
    }

    // Validate based on field type
    switch (type) {
      case 'email':
        if (!isValidEmail(value)) {
          errors[name] = 'Please enter a valid email address';
          isValid = false;
        }
        break;
      case 'password':
        const passwordErrors = validatePassword(value);
        if (passwordErrors.length > 0) {
          errors[name] = passwordErrors;
          isValid = false;
        }
        break;
      case 'username':
        const usernameErrors = validateUsername(value);
        if (usernameErrors.length > 0) {
          errors[name] = usernameErrors;
          isValid = false;
        }
        break;
      case 'number':
        fieldError = validateNumber(value, { min, max, required });
        if (fieldError) {
          errors[name] = fieldError;
          isValid = false;
        }
        break;
      case 'text':
        fieldError = validateText(value, { minLength, maxLength, required });
        if (fieldError) {
          errors[name] = fieldError;
          isValid = false;
        }
        break;
      case 'date':
        fieldError = validateDate(value);
        if (fieldError) {
          errors[name] = fieldError;
          isValid = false;
        }
        break;
      default:
        break;
    }
  });

  return { isValid, errors };
};
