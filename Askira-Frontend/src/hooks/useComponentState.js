import { useReducer, useCallback } from 'react';

/**
 * Custom hook for managing component state in complex components
 * Provides a standardized way to handle loading, error, and data states
 * 
 * @param {Object} initialState - Initial state object
 * @returns {Object} State and action creators
 */
const useComponentState = (initialState = {}) => {
  // Define the initial state with default values
  const defaultState = {
    isLoading: false,
    error: null,
    data: null,
    ...initialState
  };

  // Define action types
  const ACTIONS = {
    START_LOADING: 'START_LOADING',
    STOP_LOADING: 'STOP_LOADING',
    SET_ERROR: 'SET_ERROR',
    CLEAR_ERROR: 'CLEAR_ERROR',
    SET_DATA: 'SET_DATA',
    RESET: 'RESET',
    UPDATE_STATE: 'UPDATE_STATE'
  };

  // Reducer function to handle state updates
  const reducer = (state, action) => {
    switch (action.type) {
      case ACTIONS.START_LOADING:
        return {
          ...state,
          isLoading: true,
          error: null
        };
      case ACTIONS.STOP_LOADING:
        return {
          ...state,
          isLoading: false
        };
      case ACTIONS.SET_ERROR:
        return {
          ...state,
          isLoading: false,
          error: action.payload
        };
      case ACTIONS.CLEAR_ERROR:
        return {
          ...state,
          error: null
        };
      case ACTIONS.SET_DATA:
        return {
          ...state,
          isLoading: false,
          error: null,
          data: action.payload
        };
      case ACTIONS.RESET:
        return defaultState;
      case ACTIONS.UPDATE_STATE:
        return {
          ...state,
          ...action.payload
        };
      default:
        return state;
    }
  };

  // Initialize the reducer
  const [state, dispatch] = useReducer(reducer, defaultState);

  // Action creators
  const startLoading = useCallback(() => {
    dispatch({ type: ACTIONS.START_LOADING });
  }, []);

  const stopLoading = useCallback(() => {
    dispatch({ type: ACTIONS.STOP_LOADING });
  }, []);

  const setError = useCallback((error) => {
    dispatch({ type: ACTIONS.SET_ERROR, payload: error });
  }, []);

  const clearError = useCallback(() => {
    dispatch({ type: ACTIONS.CLEAR_ERROR });
  }, []);

  const setData = useCallback((data) => {
    dispatch({ type: ACTIONS.SET_DATA, payload: data });
  }, []);

  const reset = useCallback(() => {
    dispatch({ type: ACTIONS.RESET });
  }, []);

  const updateState = useCallback((newState) => {
    dispatch({ type: ACTIONS.UPDATE_STATE, payload: newState });
  }, []);

  // Async operation helper
  const executeOperation = useCallback(async (operation, options = {}) => {
    const { 
      startLoadingState = true,
      transformData = data => data,
      onSuccess,
      onError
    } = options;

    try {
      if (startLoadingState) startLoading();
      const result = await operation();
      const transformedData = transformData(result);
      setData(transformedData);
      if (onSuccess) onSuccess(transformedData);
      return transformedData;
    } catch (error) {
      const errorMessage = error.customMessage || error.message || 'An error occurred';
      setError(errorMessage);
      if (onError) onError(error);
      throw error;
    }
  }, [startLoading, setData, setError]);

  return {
    state,
    startLoading,
    stopLoading,
    setError,
    clearError,
    setData,
    reset,
    updateState,
    executeOperation
  };
};

export default useComponentState;