import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { validateForm } from '../../utils/validation';
import ButtonWithLoading from '../ButtonWithLoading';

// /**
//  * Reusable form component with validation and loading state
//  */
const Form = ({
  initialValues,
  validationSchema,
  onSubmit,
  children,
  submitText = 'Submit',
  submitButtonClass = 'bg-blue-600 hover:bg-blue-700 text-white',
  resetButton = false,
  resetText = 'Reset',
  resetButtonClass = 'bg-gray-300 hover:bg-gray-400 text-gray-800 mr-2',
  className = '',
}) => {
  const [formData, setFormData] = useState(initialValues || {});
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [touched, setTouched] = useState({});

  const safeValidationSchema = Array.isArray(validationSchema) ? validationSchema : [];

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    const fieldValue = type === 'checkbox' ? checked : value;

    setFormData((prev) => ({
      ...prev,
      [name]: fieldValue,
    }));

    // Mark field as touched
    if (!touched[name]) {
      setTouched((prev) => ({
        ...prev,
        [name]: true,
      }));
    }

   // Validate field on change if it's been touched
    if (touched[name]) {
      const { errors: fieldErrors } = validateForm(
        { [name]: fieldValue },
        [safeValidationSchema.find(field => field.name === name)]
      );

      setErrors((prev) => ({
        ...prev,
        [name]: fieldErrors[name] || null,
      }));
    }
  };

  const handleBlur = (e) => {
    const { name } = e.target;

    // Mark field as touched
    setTouched((prev) => ({
      ...prev,
      [name]: true,
    }));

  // Validate field on blur
    const { errors: fieldErrors } = validateForm(
      { [name]: formData[name] },
      [safeValidationSchema.find(field => field.name === name)]
    );

    setErrors((prev) => ({
      ...prev,
      [name]: fieldErrors[name] || null,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    // Validate all fields
    const { isValid, errors: validationErrors } = validateForm(formData, safeValidationSchema);
    setErrors(validationErrors);

    // Mark all fields as touched
    const allTouched = safeValidationSchema.reduce((acc, field) => {
      acc[field.name] = true;
      return acc;
    }, {});
    setTouched(allTouched);

    if (!isValid) return;

    setIsSubmitting(true);
    try {
      await onSubmit(formData);
    } catch (error) {
      console.error('Form submission error:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReset = () => {
    setFormData(initialValues || {});
    setErrors({});
    setTouched({});
  };

  //Clone children and inject props
  const childrenWithProps = React.Children.map(children, child => {
    // Skip if child is not a valid element
    if (!React.isValidElement(child)) return child;

    // Skip if child doesn't have a name prop (not a form field)
    if (!child.props.name) return child;

    return React.cloneElement(child, {
      value: formData[child.props.name] || '',
      onChange: handleChange,
      onBlur: handleBlur,
      error: touched[child.props.name] ? errors[child.props.name] : null,
    });
  });

  return (
    <form onSubmit={handleSubmit} className={className}>
      {childrenWithProps}

      <div className="flex justify-end mt-4">
        {resetButton && (
          <ButtonWithLoading
            type="button"
            onClick={handleReset}
            className={resetButtonClass}
            disabled={isSubmitting}
          >
            {resetText}
          </ButtonWithLoading>
        )}

        <ButtonWithLoading
          type="submit"
          className={submitButtonClass}
          isLoading={isSubmitting}
        >
          {submitText}
        </ButtonWithLoading>
      </div>
    </form>
  );
};

Form.propTypes = {
  initialValues: PropTypes.object,
  validationSchema: PropTypes.arrayOf(
    PropTypes.shape({
      name: PropTypes.string.isRequired,
      type: PropTypes.string.isRequired,
      required: PropTypes.bool,
      min: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
      max: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
      minLength: PropTypes.number,
      maxLength: PropTypes.number,
      validate: PropTypes.func,
    })
  ).isRequired,
  onSubmit: PropTypes.func.isRequired,
  children: PropTypes.node.isRequired,
  submitText: PropTypes.string,
  submitButtonClass: PropTypes.string,
  resetButton: PropTypes.bool,
  resetText: PropTypes.string,
  resetButtonClass: PropTypes.string,
  className: PropTypes.string,
};

 export default Form;
