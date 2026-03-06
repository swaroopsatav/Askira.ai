import React from 'react';
import PropTypes from 'prop-types';
import Modal from '../Modal';
import { Form } from './index';

/**
 * Reusable form modal component that combines Modal and Form components
 * This reduces duplication in modal forms across the application
 */
const FormModal = ({
  isOpen,
  onClose,
  onSubmit,
  showError,
  title,
  initialValues,
  validationSchema,
  submitText,
  submitButtonClass,
  resetButton = false,
  resetText,
  resetButtonClass,
  children,
  confirmBeforeSubmit = false,
  confirmMessage = 'Are you sure you want to submit this form?',
}) => {
  // Handle form submission
  const handleSubmit = async (formData) => {
    try {
      // Show confirmation dialog if required
      if (confirmBeforeSubmit) {
        const confirmed = window.confirm(confirmMessage);
        if (!confirmed) return;
      }

      await onSubmit(formData);
      onClose();
    } catch (err) {
      console.error(err);
      if (showError) {
        showError(err.customMessage || 'An error occurred. Please try again.');
      }
      throw err; // Re-throw to let Form component handle the error state
    }
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={title}>
      <Form
        initialValues={initialValues}
        validationSchema={validationSchema || []}
        onSubmit={handleSubmit}
        submitText={submitText}
        submitButtonClass={submitButtonClass}
        resetButton={resetButton}
        resetText={resetText}
        resetButtonClass={resetButtonClass}
      >
        {children}
      </Form>
    </Modal>
  );
};

FormModal.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  onSubmit: PropTypes.func.isRequired,
  showError: PropTypes.func,
  title: PropTypes.string.isRequired,
  initialValues: PropTypes.object,
  validationSchema: PropTypes.array.isRequired,
  submitText: PropTypes.string,
  submitButtonClass: PropTypes.string,
  resetButton: PropTypes.bool,
  resetText: PropTypes.string,
  resetButtonClass: PropTypes.string,
  children: PropTypes.node.isRequired,
  confirmBeforeSubmit: PropTypes.bool,
  confirmMessage: PropTypes.string,
};

export default FormModal;