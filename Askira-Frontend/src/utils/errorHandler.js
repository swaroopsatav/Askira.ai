/**
 * Handles API errors consistently across the application
 * @param {Error} error - The error object from the API call
 * @param {string} [customMessage] - Optional custom error message
 * @returns {void}
 */
export const handleApiError = (error, customMessage = null) => {
    console.error('API Error:', error);
    
    let errorMessage = customMessage || 'An error occurred. Please try again.';
    
    if (error.response) {
        // The request was made and the server responded with a status code
        // that falls out of the range of 2xx
        const { status, data } = error.response;
        
        if (data?.message) {
            errorMessage = data.message;
        } else if (status === 401) {
            errorMessage = 'You are not authorized. Please log in again.';
        } else if (status === 403) {
            errorMessage = 'You do not have permission to perform this action.';
        } else if (status === 404) {
            errorMessage = 'The requested resource was not found.';
        } else if (status >= 500) {
            errorMessage = 'A server error occurred. Please try again later.';
        }
    } else if (error.request) {
        // The request was made but no response was received
        errorMessage = 'No response from server. Please check your internet connection.';
    } else if (error.message) {
        // Something happened in setting up the request that triggered an Error
        errorMessage = error.message;
    }
    
    // Here you could also integrate with a notification system like toast notifications
    // For example: toast.error(errorMessage);
    
    // For now, we'll just log it to the console
    console.error(errorMessage);
    
    // Re-throw the error in case the caller wants to handle it further
    throw new Error(errorMessage);
};

export default {
    handleApiError
};
