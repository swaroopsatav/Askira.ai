import { useState, useEffect, useCallback, useRef } from 'react';

// WebSocket connection status constants
export const WS_STATUS = {
  CONNECTING: 'connecting',
  OPEN: 'open',
  CLOSING: 'closing',
  CLOSED: 'closed',
};

// Base WebSocket URL - use secure WebSocket if the site is served over HTTPS
const getWebSocketBaseUrl = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const host = import.meta.env.VITE_WS_URL || window.location.host;
  return `${protocol}//${host}`;
};

// Create a WebSocket connection to a chat session
// export const createChatWebSocket = (sessionId, token) => {
//   if (!sessionId) {
//     throw new Error('Session ID is required to create a WebSocket connection');
//   }
//
//   const baseUrl = getWebSocketBaseUrl();
//   const wsUrl = `${baseUrl}/ws/chat/${sessionId}/`;
//   
//   const socket = new WebSocket(wsUrl);
//   
//   // Add authentication token to the connection if provided
//   if (token) {
//     socket.onopen = () => {
//       socket.send(JSON.stringify({
//         type: 'authenticate',
//         token: token
//       }));
//     };
//   }
//   
//   return socket;
// };

// Custom hook for managing WebSocket connections
// export const useChatWebSocket = (sessionId) => {
//   const [status, setStatus] = useState(WS_STATUS.CLOSED);
//   const [messages, setMessages] = useState([]);
//   const [error, setError] = useState(null);
//   const socketRef = useRef(null);
//   const token = localStorage.getItem('access_token');
//
//   // Initialize WebSocket connection
//   useEffect(() => {
//     if (!sessionId) return;
//
//     setStatus(WS_STATUS.CONNECTING);
//     
//     try {
//       const socket = createChatWebSocket(sessionId, token);
//       socketRef.current = socket;
//
//       // Connection opened
//       socket.onopen = () => {
//         setStatus(WS_STATUS.OPEN);
//         setError(null);
//       };
//
//       // Listen for messages
//       socket.onmessage = (event) => {
//         const data = JSON.parse(event.data);
//         
//         // Handle different message types
//         if (data.type === 'chat_message') {
//           setMessages((prevMessages) => [
//             ...prevMessages,
//             {
//               id: data.message_id,
//               sender: data.sender,
//               message: data.message,
//               timestamp: data.timestamp,
//               attachments: data.attachments || []
//             }
//           ]);
//         } else if (data.type === 'chat_history') {
//           setMessages(data.messages.map(msg => ({
//             id: msg.id,
//             sender: msg.role === 'user' ? 'user' : 'assistant',
//             message: msg.content,
//             timestamp: msg.timestamp,
//             attachments: msg.attachments || []
//           })));
//         }
//       };
//
//       // Connection closed
//       socket.onclose = (event) => {
//         setStatus(WS_STATUS.CLOSED);
//         if (event.code !== 1000) {
//           setError(`WebSocket connection closed unexpectedly: ${event.reason}`);
//         }
//       };
//
//       // Connection error
//       socket.onerror = (error) => {
//         setError('WebSocket error: ' + error.message);
//         setStatus(WS_STATUS.CLOSED);
//       };
//
//       // Clean up on unmount
//       return () => {
//         if (socket.readyState === WebSocket.OPEN) {
//           socket.close();
//         }
//       };
//     } catch (err) {
//       setError('Failed to create WebSocket connection: ' + err.message);
//       setStatus(WS_STATUS.CLOSED);
//     }
//   }, [sessionId, token]);
//
//   // Send a message through the WebSocket
//   const sendMessage = useCallback((content) => {
//     if (socketRef.current?.readyState === WebSocket.OPEN) {
//       socketRef.current.send(JSON.stringify({
//         type: 'message',
//         message: content,
//         message_id: Date.now().toString()
//       }));
//       return true;
//     }
//     return false;
//   }, []);
//
//   // Send typing status
//   const sendTypingStatus = useCallback((isTyping) => {
//     if (socketRef.current?.readyState === WebSocket.OPEN) {
//       socketRef.current.send(JSON.stringify({
//         type: 'typing',
//         is_typing: isTyping
//       }));
//     }
//   }, []);
//
//   return {
//     status,
//     messages,
//     error,
//     sendMessage,
//     sendTypingStatus
//   };
// };