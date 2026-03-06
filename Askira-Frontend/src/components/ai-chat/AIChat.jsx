import React, { useState, useRef, useEffect, useCallback } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { Button, TextField, Box, Paper, Typography, Avatar, CircularProgress, Snackbar, Alert } from '@mui/material';
import api, { getCsrfToken } from '../../utils/api';
import SendIcon from '@mui/icons-material/Send';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';

// Function to ensure we have a valid session with both CSRF and auth tokens
const ensureSession = async () => {
  try {
    // First ensure we have a valid CSRF token
    await api.get('/core/csrf/', {
      withCredentials: true,
      headers: {
        'X-Requested-With': 'XMLHttpRequest'
      }
    });
    
    // Check if we have an access token
    const token = localStorage.getItem('access_token');
    if (!token) {
      console.error('No access token found');
      return false;
    }
    
    // Verify the token is still valid by fetching the user's profile
    try {
      await api.get('/users/profile/me/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'X-Requested-With': 'XMLHttpRequest'
        },
        withCredentials: true
      });
      return true;
    } catch (error) {
      if (error.response?.status === 401) {
        // Token is invalid, try to refresh it
        try {
          const refreshToken = localStorage.getItem('refresh_token');
          if (!refreshToken) throw new Error('No refresh token');
          
          const response = await api.post('/users/token/refresh/', {
            refresh: refreshToken
          });
          
          if (response.data?.access) {
            localStorage.setItem('access_token', response.data.access);
            return true;
          }
        } catch (refreshError) {
          console.error('Token refresh failed:', refreshError);
          // Clear invalid tokens
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
          return false;
        }
      }
      throw error;
    }
  } catch (error) {
    console.error('Error ensuring session:', error);
    // If we get a 403, it might be a CSRF issue - try to get a new CSRF token
    if (error.response?.status === 403) {
      try {
        await api.get('/core/csrf/', {
          withCredentials: true,
          headers: {
            'X-Requested-With': 'XMLHttpRequest'
          }
        });
        return true;
      } catch (csrfError) {
        console.error('CSRF token refresh failed:', csrfError);
      }
    }
    return false;
  }
};

const AIChat = () => {
  const { currentUser } = useAuth();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentChat, setCurrentChat] = useState(null);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const showError = (message) => {
    setError(message);
    setTimeout(() => setError(null), 5000);
  };

  const createNewChat = async () => {
    try {
      console.log('Creating new chat...');
      
      // Ensure we have a valid session with both CSRF and auth tokens
      const hasSession = await ensureSession();
      if (!hasSession) {
        throw new Error('Please log in to start a new chat');
      }
      
      // Get the current user's token
      const token = localStorage.getItem('access_token');
      if (!token) {
        throw new Error('Authentication required');
      }
      
      console.log('Sending chat creation request with token:', token.substring(0, 10) + '...');
      
      // Get CSRF token
      const csrfToken = await getCsrfToken();
      if (!csrfToken) {
        throw new Error('Failed to get CSRF token');
      }
      
      console.log('Using CSRF token for new chat:', csrfToken.substring(0, 10) + '...');
      
      const response = await api.post('/ai-chat/chats/', 
        {
          title: 'New Chat',
          metadata: {}
        },
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest'
          },
          withCredentials: true
        }
      );
      
      console.log('Chat created:', response.data);
      
      if (!response.data || !response.data.id) {
        throw new Error('Invalid response format from server');
      }
      
      setCurrentChat(response.data.id);
      setMessages([]);
      return response.data.id;
    } catch (error) {
      console.error('Error creating chat:', error);
      const errorMessage = error.response?.data?.detail || 
                         error.response?.data?.message || 
                         error.message || 
                         'Failed to create chat. Please try again.';
      showError(errorMessage);
      return null;
    }
  };

  const sendMessage = async (e) => {
    e?.preventDefault();
    
    if (!input.trim() || isLoading) return;
    
    const userMessage = {
      content: input.trim(),
      timestamp: new Date().toISOString(),
      isUser: true
    };
    
    // Add user message to chat immediately
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    
    // Clear any previous errors
    setError(null);
    
    try {
      // Ensure we have a valid session with both CSRF and auth tokens
      const hasSession = await ensureSession();
      if (!hasSession) {
        throw new Error('Your session has expired. Please refresh the page and log in again.');
      }
      
      // Get the current user's token
      const token = localStorage.getItem('access_token');
      if (!token) {
        throw new Error('Authentication required');
      }
      
      // Create a new chat if one doesn't exist
      let chatId = currentChat;
      if (!chatId) {
        chatId = await createNewChat();
        if (!chatId) {
          throw new Error('Failed to create a new chat');
        }
      }

      console.log('Sending message to chat:', chatId);
      
      // Get CSRF token
      const csrfToken = await getCsrfToken();
      if (!csrfToken) {
        throw new Error('Failed to get CSRF token');
      }
      
      console.log('Using CSRF token:', csrfToken.substring(0, 10) + '...');
      
      // Prepare the message data with proper formatting
      const messageData = {
        content: String(userMessage.content).trim(),
        metadata: {
          timestamp: new Date().toISOString(),
          user_id: currentUser?.id || 'anonymous',
          role: 'user'
        }
      };
      
      // Validate the content before sending
      if (!messageData.content) {
        setError('Message content cannot be empty');
        throw new Error('Message content cannot be empty');
      }
      
      console.log('Sending message data:', JSON.stringify(messageData, null, 2));
      
      try {
        // Make the API request with proper headers and error handling
        const response = await api.post(
          `/ai-chat/chats/${chatId}/messages/`,
          JSON.stringify(messageData), // Explicitly stringify the data
          {
            headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': csrfToken,
              'X-Requested-With': 'XMLHttpRequest',
              'Accept': 'application/json'
            },
            withCredentials: true,
            validateStatus: (status) => status < 500, // Don't throw for 4xx errors
            transformRequest: [(data, headers) => {
              // Ensure we're sending proper JSON
              if (typeof data === 'string') return data;
              return JSON.stringify(data);
            }],
            timeout: 30000, // 30 second timeout
            maxContentLength: Infinity, // Allow large responses
            maxBodyLength: Infinity    // Allow large requests
          }
        );
        
        // Log response details
        console.log('Response status:', response.status);
        console.log('Response headers:', response.headers);
        console.log('Response data:', response.data);

        // Handle successful response
        if (response.status >= 200 && response.status < 300) {
          console.log('Message response:', response.data);
          if (!response.data || !response.data.ai_message) {
            throw new Error('Invalid response format from server');
          }
          
          // Add AI response to the chat
          setMessages(prev => [
            ...prev, 
            {
              role: 'assistant',
              content: response.data.ai_message.content,
              timestamp: new Date().toISOString(),
              isUser: false
            }
          ]);
        } else {
          // Handle error responses
          throw new Error(`Server returned status ${response.status}: ${response.statusText}`);
        }
      } catch (error) {
        console.error('API Error:', error);
        let errorMessage = 'Failed to send message';
        
        // Handle different error types
        if (error.response) {
          // The request was made and the server responded
          console.error('Response data:', error.response.data);
          console.error('Response status:', error.response.status);
          
          if (error.response.data && error.response.data.error) {
            errorMessage = error.response.data.error;
          } else if (error.response.data && error.response.data.details) {
            errorMessage = Object.values(error.response.data.details).flat().join(', ');
          }
        } else if (error.request) {
          // The request was made but no response was received
          errorMessage = 'No response from server. Please check your connection.';
          console.error('No response received:', error.request);
        } else {
          // Something happened in setting up the request
          errorMessage = error.message;
          console.error('Request setup error:', error.message);
        }
        
        // Show error to user
        setError(errorMessage);
        throw new Error(errorMessage);
      }

    } catch (error) {
      console.error('Error sending message:', error);
      showError('Failed to send message. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(e);
    }
  };

  return (
    <>
      {error && (
        <Snackbar 
          open={!!error} 
          autoHideDuration={6000} 
          onClose={() => setError(null)}
          anchorOrigin={{ vertical: 'top', horizontal: 'center' }}
        >
          <Alert onClose={() => setError(null)} severity="error" sx={{ width: '100%' }}>
            {error}
          </Alert>
        </Snackbar>
      )}
    <Box sx={{ 
      display: 'flex', 
      flexDirection: 'column', 
      height: '100vh',
      backgroundColor: '#f5f5f5',
      padding: 2
    }}>
      <Paper 
        elevation={3} 
        sx={{ 
          flex: 1, 
          display: 'flex', 
          flexDirection: 'column',
          overflow: 'hidden',
          backgroundColor: 'white',
          borderRadius: 2
        }}
      >
        {/* Chat header */}
        <Box sx={{ 
          padding: 2, 
          borderBottom: '1px solid #e0e0e0',
          backgroundColor: '#f8f9fa',
          display: 'flex',
          alignItems: 'center',
          gap: 1
        }}>
          <SmartToyIcon color="primary" />
          <Typography variant="h6" component="div">
            AI Study Assistant
          </Typography>
        </Box>

        {/* Messages area */}
        <Box sx={{ 
          flex: 1, 
          overflowY: 'auto',
          padding: 2,
          display: 'flex',
          flexDirection: 'column',
          gap: 2
        }}>
          {messages.length === 0 ? (
            <Box sx={{ 
              flex: 1, 
              display: 'flex', 
              flexDirection: 'column', 
              alignItems: 'center', 
              justifyContent: 'center',
              color: 'text.secondary',
              textAlign: 'center',
              p: 3
            }}>
              <SmartToyIcon sx={{ fontSize: 60, mb: 2, opacity: 0.5 }} />
              <Typography variant="h6">How can I help you study today?</Typography>
              <Typography variant="body2" sx={{ mt: 1, maxWidth: '80%' }}>
                Ask me about study techniques, time management, or any academic topic.
              </Typography>
            </Box>
          ) : (
            messages.map((message, index) => (
              <Box 
                key={index}
                sx={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: message.isUser ? 'flex-end' : 'flex-start',
                  alignSelf: message.isUser ? 'flex-end' : 'flex-start',
                  maxWidth: '80%',
                  ml: message.isUser ? 'auto' : 0,
                  mr: message.isUser ? 0 : 'auto'
                }}
              >
                <Box 
                  sx={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 1,
                    mb: 0.5,
                    alignSelf: message.isUser ? 'flex-end' : 'flex-start'
                  }}
                >
                  {!message.isUser && (
                    <Avatar sx={{ width: 28, height: 28, bgcolor: 'primary.main' }}>
                      <SmartToyIcon sx={{ fontSize: 16 }} />
                    </Avatar>
                  )}
                  <Typography variant="caption" color="text.secondary">
                    {message.isUser ? 'You' : 'AI Assistant'}
                  </Typography>
                  {message.isUser && (
                    <Avatar sx={{ width: 28, height: 28, bgcolor: 'grey.300' }}>
                      <PersonIcon sx={{ color: 'grey.700', fontSize: 16 }} />
                    </Avatar>
                  )}
                </Box>
                <Paper
                  elevation={0}
                  sx={{
                    p: 2,
                    borderRadius: 2,
                    backgroundColor: message.isUser ? 'primary.light' : 'grey.100',
                    color: message.isUser ? 'primary.contrastText' : 'text.primary',
                    borderTopLeftRadius: message.isUser ? 12 : 0,
                    borderTopRightRadius: message.isUser ? 0 : 12,
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-word',
                    border: message.isError ? '1px solid' : 'none',
                    borderColor: message.isError ? 'error.main' : 'transparent'
                  }}
                >
                  <Typography variant="body1">
                    {message.content}
                  </Typography>
                  <Typography 
                    variant="caption" 
                    display="block" 
                    textAlign="right"
                    sx={{ 
                      mt: 1, 
                      opacity: 0.7,
                      color: message.isUser ? 'primary.contrastText' : 'text.secondary'
                    }}
                  >
                    {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </Typography>
                </Paper>
              </Box>
            ))
          )}
          <div ref={messagesEndRef} />
          {isLoading && (
            <Box sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: 1,
              p: 1,
              alignSelf: 'flex-start',
              backgroundColor: 'grey.100',
              borderRadius: 2,
              maxWidth: '80%'
            }}>
              <CircularProgress size={20} />
              <Typography variant="body2">AI is thinking...</Typography>
            </Box>
          )}
        </Box>

        {/* Input area */}
        <Box 
          component="form" 
          onSubmit={sendMessage}
          sx={{ 
            p: 2, 
            borderTop: '1px solid #e0e0e0',
            backgroundColor: 'white'
          }}
        >
          <Box sx={{ display: 'flex', gap: 1 }}>
            <TextField
              fullWidth
              variant="outlined"
              placeholder="Type your message..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
              multiline
              maxRows={4}
              sx={{
                '& .MuiOutlinedInput-root': {
                  borderRadius: 4,
                  backgroundColor: '#f8f9fa',
                  '&:hover': {
                    backgroundColor: '#f1f3f5',
                  },
                  '&.Mui-focused': {
                    backgroundColor: 'white',
                  },
                },
              }}
            />
            <Button
              type="submit"
              variant="contained"
              color="primary"
              disabled={!input.trim() || isLoading}
              sx={{
                minWidth: '56px',
                height: '56px',
                borderRadius: '50%',
                padding: 0,
              }}
            >
              <SendIcon />
            </Button>
          </Box>
          <Typography 
            variant="caption" 
            display="block" 
            textAlign="center" 
            color="text.secondary"
            sx={{ mt: 1 }}
          >
            Press Enter to send, Shift+Enter for a new line
          </Typography>
        </Box>
      </Paper>
    </Box>
    </>
  );
};

export default AIChat;
