import React from 'react';

function Button({
                    children,
                    type = 'button',
                    onClick,
                    loading = false,
                    disabled = false,
                    className = '',
                    variant = 'primary' // primary, secondary, danger
                }) {
    // Base styles
    const baseStyles = 'px-4 py-2 rounded font-medium focus:outline-none transition-colors duration-200';

    // Variant styles mapped to CSS classes
    const btnClasses = {
        primary: 'btn-primary bg-blue-500 hover:bg-blue-600 text-white',
        secondary: 'btn-secondary bg-gray-200 hover:bg-gray-300 text-gray-800',
        danger: 'btn-danger bg-red-500 hover:bg-red-600 text-white'
    };

    // Disabled styles
    const disabledStyles = 'opacity-50 cursor-not-allowed';

    // Combine styles
    const buttonStyles = `
    ${baseStyles} 
    ${btnClasses[variant]} 
    ${(disabled || loading) ? disabledStyles : ''}
    ${className}
  `;

    return (
        <button
            type={type}
            onClick={onClick}
            disabled={disabled || loading}
            className={buttonStyles}
        >
            {loading ? (
                <div className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg"
                         fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor"
                                strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor"
                              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Loading...
                </div>
            ) : children}
        </button>
    );
}

export default Button;