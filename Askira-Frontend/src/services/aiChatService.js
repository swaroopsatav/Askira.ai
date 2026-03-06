import api from './api';

// Base URL for AI chat endpoints
const API_URL = '/ai-chat';

const AI_CHAT_API = '/api/v1/ai-chat';

/**
 * Get all chats for the current user
 * @returns {Promise<Array>} List of chat objects
 */
export const getChats = async () => {
  try {
    console.log('[AIChatService] Fetching chats...');
    const response = await api.get(`${AI_CHAT_API}/chats/`);
    console.log('[AIChatService] Successfully fetched chats');
    return response.data;
  } catch (error) {
    console.error('[AIChatService] Error fetching chats:', error);
    if (error.response) {
      console.error('Response data:', error.response.data);
      console.error('Response status:', error.response.status);
      console.error('Response headers:', error.response.headers);
    }
    throw error;
  }
};

/**
 * Get a single chat by ID
 * @param {number} chatId - The ID of the chat to retrieve
 * @returns {Promise<Object>} The chat object with messages
 */
export const getChat = async (chatId) => {
  try {
    console.log(`[AIChatService] Fetching chat ${chatId}...`);
    const response = await api.get(`${AI_CHAT_API}/chats/${chatId}/`);
    console.log(`[AIChatService] Successfully fetched chat ${chatId}`);
    return response.data;
  } catch (error) {
    console.error(`[AIChatService] Error fetching chat ${chatId}:`, error);
    if (error.response) {
      console.error('Response data:', error.response.data);
    }
    throw error;
  }
};

/**
 * Create a new chat
 * @param {string} title - The title of the new chat
 * @returns {Promise<Object>} The created chat object
 */
export const createChat = async (title) => {
  try {
    console.log('[AIChatService] Creating new chat...');
    const response = await api.post(`${AI_CHAT_API}/chats/`, { title });
    console.log('[AIChatService] Successfully created chat:', response.data.id);
    return response.data;
  } catch (error) {
    console.error('[AIChatService] Error creating chat:', error);
    if (error.response) {
      console.error('Response data:', error.response.data);
    }
    throw error;
  }
};

/**
 * Send a message in a chat
 * @param {number} chatId - The ID of the chat
 * @param {string} message - The message content
 * @returns {Promise<Object>} The created message object
 */
export const sendMessage = async (chatId, message) => {
  try {
    console.log(`[AIChatService] Sending message to chat ${chatId}...`);
    const response = await api.post(`${AI_CHAT_API}/chats/${chatId}/messages/`, { 
      content: message,
      role: 'user' 
    });
    console.log(`[AIChatService] Successfully sent message to chat ${chatId}`);
    return response.data;
  } catch (error) {
    console.error(`[AIChatService] Error sending message to chat ${chatId}:`, error);
    if (error.response) {
      console.error('Response data:', error.response.data);
      console.error('Response status:', error.response.status);
      console.error('Response headers:', error.response.headers);
      
      // If we get a 403, log CSRF token info
      if (error.response.status === 403) {
        console.error('CSRF Token Error - Possible issues:');
        console.error('1. CSRF token might be missing or invalid');
        console.error('2. Session might be expired');
        console.error('3. CORS might not be properly configured');
      }
    }
    throw error;
  }
};

/**
 * Mark a chat as complete
 * @param {number} chatId - The ID of the chat to complete
 * @returns {Promise<Object>} The updated chat object
 */
export const completeChat = async (chatId) => {
  try {
    console.log(`[AIChatService] Completing chat ${chatId}...`);
    const response = await api.post(`${AI_CHAT_API}/chats/${chatId}/complete/`);
    console.log(`[AIChatService] Successfully completed chat ${chatId}`);
    return response.data;
  } catch (error) {
    console.error(`[AIChatService] Error completing chat ${chatId}:`, error);
    if (error.response) {
      console.error('Response data:', error.response.data);
    }
    throw error;
  }
};

/**
 * Delete a chat
 * @param {number} chatId - The ID of the chat to delete
 * @returns {Promise<Object>} The response data
 */
export const deleteChat = async (chatId) => {
  try {
    console.log(`[AIChatService] Deleting chat ${chatId}...`);
    const response = await api.delete(`${AI_CHAT_API}/chats/${chatId}/`);
    console.log(`[AIChatService] Successfully deleted chat ${chatId}`);
    return response.data;
  } catch (error) {
    console.error(`[AIChatService] Error deleting chat ${chatId}:`, error);
    if (error.response) {
      console.error('Response data:', error.response.data);
    }
    throw error;
  }
};
