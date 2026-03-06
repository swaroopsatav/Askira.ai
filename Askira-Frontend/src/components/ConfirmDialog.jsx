import React from 'react';
import PropTypes from 'prop-types';
import ButtonWithLoading from './ButtonWithLoading';

/**
 * Confirmation dialog component for destructive actions
 */
const ConfirmDialog = ({
  isOpen,
  onClose,
  onConfirm,
  title = 'Confirm Action',
  message = 'Are you sure you want to proceed?',
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  isLoading = false,
  confirmButtonClass = 'bg-red-600 hover:bg-red-700 text-white',
  cancelButtonClass = 'bg-gray-300 hover:bg-gray-400 text-gray-800 mr-2'
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-lg max-w-md w-full p-6 mx-auto">
        <h2 className="text-xl font-bold mb-4">{title}</h2>
        <p className="mb-6">{message}</p>
        <div className="flex justify-end">
          <ButtonWithLoading
            onClick={onClose}
            className={cancelButtonClass}
            disabled={isLoading}
          >
            {cancelText}
          </ButtonWithLoading>
          <ButtonWithLoading
            onClick={onConfirm}
            className={confirmButtonClass}
            isLoading={isLoading}
          >
            {confirmText}
          </ButtonWithLoading>
        </div>
      </div>
    </div>
  );
};

ConfirmDialog.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  onConfirm: PropTypes.func.isRequired,
  title: PropTypes.string,
  message: PropTypes.string,
  confirmText: PropTypes.string,
  cancelText: PropTypes.string,
  isLoading: PropTypes.bool,
  confirmButtonClass: PropTypes.string,
  cancelButtonClass: PropTypes.string
};

export default ConfirmDialog;