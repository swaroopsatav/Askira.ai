// COMMENTED OUT: ChatPage component and all its code due to chats app being disabled.
// import React, { useState, useEffect, useRef } from 'react';
// import ChatBubble from '../components/ChatBubble';
// import MessageInput from '../components/MessageInput';
// import LoadingIndicator from '../components/LoadingIndicator';
// import AvatarIcon from '../components/AvatarIcon';
// import ContextPanel from '../components/ContextPanel';
// import { chatAPI } from "../utils/api.js";
// import { useAuth } from '../contexts/AuthContext';
// import { useChatWebSocket, WS_STATUS } from '../utils/websocket';
// import '../components/ConnectionStatus.css';
// import './ChatPage.css';

// const ChatPage = () => {
//   const [loading, setLoading] = useState(false);
//   const [sessionId, setSessionId] = useState(null);
//   const [isTyping, setIsTyping] = useState(false);
//   const [expandedMessage, setExpandedMessage] = useState(null);
//   const [contextTags, setContextTags] = useState([]);
//   const [isContextAware, setIsContextAware] = useState(false);
//   const [criticalThinkingMode, setCriticalThinkingMode] = useState(false);
//   const [thinkingLevel, setThinkingLevel] = useState(0); // 0: normal, 1: basic, 2: intermediate, 3: advanced
//   const [homeworkMode, setHomeworkMode] = useState(false);
//   const [hintLevel, setHintLevel] = useState(0); // 0: no hints, 1: general hint, 2: specific hint, 3: detailed guidance
//   const [mindfulnessMode, setMindfulnessMode] = useState(false);
//   const [mindfulnessLevel, setMindfulnessLevel] = useState(0); // 0: none, 1: beginner, 2: intermediate, 3: advanced
//   const [motivationalSupport, setMotivationalSupport] = useState(false); // Whether to show motivational support
//   const chatBodyRef = useRef(null);
//   const { currentUser } = useAuth();

//   // Use the WebSocket hook
//   const {
//     status: wsStatus,
//     messages: wsMessages,
//     error: wsError,
//     sendMessage: wsSendMessage
//   } = useChatWebSocket(sessionId);

//   // Start a new chat session
//   useEffect(() => {
//     const startSession = async () => {
//       setLoading(true);
//       try {
//         const response = await chatAPI.startChat();
//         setSessionId(response.data.session_id);
//       } catch (error) {
//         console.error('Failed to start session:', error);
//       } finally {
//         setLoading(false);
//       }
//     };

//     if (currentUser) {
//       startSession();
//     }
//   }, [currentUser]);

//   // Display WebSocket connection errors
//   useEffect(() => {
//     if (wsError) {
//       console.error('WebSocket error:', wsError);
//     }
//   }, [wsError]);

//   // Auto-scroll to bottom when new messages arrive
//   useEffect(() => {
//     if (chatBodyRef.current) {
//       chatBodyRef.current.scrollTop = chatBodyRef.current.scrollHeight;
//     }
//   }, [wsMessages]);

//   // Send a message to the backend via WebSocket
//   const handleSendMessage = (message) => {
//     if (!message.trim() || !sessionId) return;

//     // Show typing animation before AI responds
//     setIsTyping(true);

//     // If critical thinking mode is enabled, append a special tag to the message
//     // This is a simple way to signal to the backend that critical thinking mode is enabled
//     // In a real implementation, this would be handled more elegantly
//     let enhancedMessage = message;
//     if (criticalThinkingMode) {
//       // We could add metadata here, but for simplicity we'll just use the message as is
//       // The backend already has instructions for critical thinking in the system message
//     }

//     // No need to update messages state manually, the WebSocket will handle it
//     const sent = wsSendMessage(enhancedMessage);

//     if (!sent) {
//       console.error('Failed to send message: WebSocket not connected');
//     } else {
//       // Hide typing animation after a delay (simulating AI thinking and typing)
//       // In a real app, this would be controlled by the server
//       setTimeout(() => {
//         setIsTyping(false);

//         // Reset context-aware flag after each message
//         // In a real implementation, this would be determined by the backend
//         setIsContextAware(contextTags.length > 0);
//       }, 1500); // Adjust timing as needed
//     }
//   };

//   // Toggle critical thinking mode
//   const toggleCriticalThinkingMode = () => {
//     setCriticalThinkingMode(!criticalThinkingMode);
//     // Reset thinking level when toggling mode
//     setThinkingLevel(0);
//   };

//   // Increase thinking level (challenge my thinking)
//   const increaseThinkingLevel = () => {
//     // Cycle through thinking levels (0-3)
//     const newLevel = (thinkingLevel + 1) % 4;
//     setThinkingLevel(newLevel);

//     // Send a message to the AI to request deeper questions based on the new level
//     const thinkingPrompts = [
//       "I'd like to explore this topic more deeply.",
//       "Please ask me questions that challenge my assumptions.",
//       "Help me analyze this from different perspectives.",
//       "Guide me through a critical evaluation of this topic."
//     ];

//     if (newLevel > 0) {
//       handleSendMessage(thinkingPrompts[newLevel - 1]);
//     }
//   };

//   // Toggle homework mode
//   const toggleHomeworkMode = () => {
//     setHomeworkMode(!homeworkMode);
//     // Reset hint level when toggling mode
//     setHintLevel(0);
//   };

//   // Request a hint for homework
//   const requestHint = () => {
//     // Cycle through hint levels (0-3)
//     const newLevel = (hintLevel + 1) % 4;
//     setHintLevel(newLevel);

//     // Send a message to the AI to request a hint based on the new level
//     const hintPrompts = [
//       "Could you give me a hint to help solve this problem?",
//       "I'm still stuck. Can you provide a more specific hint?",
//       "I need more guidance. Can you break down the next step for me?",
//       "I've tried everything. Can you guide me through the solution process step by step?"
//     ];

//     if (newLevel > 0) {
//       handleSendMessage(hintPrompts[newLevel - 1]);
//     }
//   };

//   // Toggle mindfulness mode
//   const toggleMindfulnessMode = () => {
//     setMindfulnessMode(!mindfulnessMode);
//     // Reset mindfulness level when toggling mode
//     setMindfulnessLevel(0);
//   };

//   // Request a mindfulness exercise
//   const requestMindfulnessExercise = () => {
//     // Cycle through mindfulness levels (0-3)
//     const newLevel = (mindfulnessLevel + 1) % 4;
//     setMindfulnessLevel(newLevel);

//     // Send a message to the AI to request a mindfulness exercise based on the new level
//     const mindfulnessPrompts = [
//       "Can you guide me through a quick mindfulness exercise to help me focus?",
//       "I'd like to try a breathing exercise to reduce stress. Can you guide me?",
//       "Can you provide a more advanced mindfulness technique for deeper focus?",
//       "I'd like to learn a comprehensive mindfulness practice for studying. Can you help?"
//     ];

//     if (newLevel > 0) {
//       handleSendMessage(mindfulnessPrompts[newLevel - 1]);
//     }
//   };

//   // Toggle motivational support
//   const toggleMotivationalSupport = () => {
//     setMotivationalSupport(!motivationalSupport);
//   };

//   // Request motivational support
//   const requestMotivation = (type) => {
//     // Send a message to the AI to request motivational support based on the type
//     const motivationPrompts = {
//       general: "I could use some motivation to keep studying. Can you help?",
//       procrastination: "I'm struggling with procrastination. Can you provide some motivational advice?",
//       burnout: "I'm feeling burned out from studying. Can you help me find motivation again?",
//       setback: "I didn't do well on my last test. Can you help me stay motivated?",
//       longTerm: "I need motivation to keep working toward my long-term goals. Any advice?"
//     };

//     handleSendMessage(motivationPrompts[type]);
//   };

//   // Handle bubble click
//   const handleBubbleClick = (message, sender) => {
//     // Toggle expanded state for this message
//     setExpandedMessage(expandedMessage === message ? null : message);

//     // You could add more interactive features here, like:
//     // - Copy to clipboard
//     // - Text-to-speech
//     // - Share options
//     // - Reactions
//   };

//   // Handle context updates from the ContextPanel
//   const handleContextUpdate = (updatedTags) => {
//     setContextTags(updatedTags);

//     // If we have context tags, mark the next AI response as potentially context-aware
//     if (updatedTags.length > 0) {
//       setIsContextAware(true);
//     }
//   };

//   // Handle email transcript
//   const handleEmailTranscript = async () => {
//     if (!sessionId) return;

//     try {
//       await chatAPI.emailTranscript(null, sessionId); // null will use the authenticated user's email
//       alert('Transcript sent to your email!');
//     } catch (error) {
//       console.error('Failed to send transcript:', error);
//       alert('Failed to send transcript. Please try again.');
//     }
//   };

//   // Handle complete chat
//   const handleCompleteChat = async () => {
//     if (!sessionId) return;

//     try {
//       await chatAPI.completeChat(sessionId);
//       alert('Chat completed! A transcript has been sent to your email.');
//     } catch (error) {
//       console.error('Failed to complete chat:', error);
//       alert('Failed to complete chat. Please try again.');
//     }
//   };


//   // Group messages by sender for better display
//   const groupMessagesBySender = (messages) => {
//     const groups = [];
//     let currentGroup = null;

//     messages.forEach((msg) => {
//       // If this is the first message or sender changed, create a new group
//       if (!currentGroup || currentGroup.sender !== msg.sender) {
//         currentGroup = {
//           id: msg.id || `group-${groups.length}`,
//           sender: msg.sender,
//           messages: [msg]
//         };
//         groups.push(currentGroup);
//       } else {
//         // Add to existing group
//         currentGroup.messages.push(msg);
//       }
//     });

//     return groups;
//   };

//   const messageGroups = groupMessagesBySender(wsMessages);

//   // State for panel visibility
//   const [panelVisible, setPanelVisible] = useState(true);

//   // Toggle panel visibility
//   const togglePanel = () => {
//     setPanelVisible(!panelVisible);
//   };

//   // Study assistance quick prompts
//   const studyPrompts = [
//     { 
//       category: "Study Techniques", 
//       prompts: [
//         "What are the most effective study techniques for retaining information?",
//         "How can I use the Pomodoro technique effectively?",
//         "Can you explain spaced repetition and how to implement it?"
//       ]
//     },
//     { 
//       category: "Focus Building", 
//       prompts: [
//         "How can I improve my focus while studying?",
//         "What are some strategies to avoid distractions?",
//         "How do I create an optimal study environment?"
//       ]
//     },
//     { 
//       category: "Time Management", 
//       prompts: [
//         "How can I create an effective study schedule?",
//         "What's the best way to balance study with other responsibilities?",
//         "How should I prioritize my study tasks?"
//       ]
//     }
//   ];

//   // Handle study prompt click
//   const handlePromptClick = (prompt) => {
//     handleSendMessage(prompt);
//   };

//   return (
//     <>
//       <main id="pagemain">
//         <section id="chat-section" aria-label="AI Chat Assistant">
//           <div className="chat-container">
//             <div
//               className="chat-body"
//               ref={chatBodyRef}
//               tabIndex={0}
//               aria-label="Chat messages"
//               aria-live="polite"
//               role="log"
//               style={{ outline: 'none' }}
//             >
//               <div className="chat-header">
//                 <h1>Study Assistant</h1>
//                 <div className="chat-controls">
//                   {wsStatus === WS_STATUS.OPEN && (
//                     <span className="connection-status connected">Connected</span>
//                   )}
//                   {wsStatus === WS_STATUS.CONNECTING && (
//                     <span className="connection-status connecting">Connecting...</span>
//                   )}
//                   {wsStatus === WS_STATUS.CLOSED && (
//                     <span className="connection-status disconnected">Disconnected</span>
//                   )}
//                   <button 
//                     onClick={toggleCriticalThinkingMode} 
//                     className={`critical-thinking-toggle ${criticalThinkingMode ? 'active' : ''}`}
//                     aria-label={criticalThinkingMode ? "Disable critical thinking mode" : "Enable critical thinking mode"}
//                     title={criticalThinkingMode ? "Disable critical thinking mode" : "Enable critical thinking mode"}
//                   >
//                     <span className="toggle-icon">🧠</span>
//                     <span className="toggle-text">Critical Thinking</span>
//                   </button>
//                   <button 
//                     onClick={toggleHomeworkMode} 
//                     className={`homework-mode-toggle ${homeworkMode ? 'active' : ''}`}
//                     aria-label={homeworkMode ? "Disable homework mode" : "Enable homework mode"}
//                     title={homeworkMode ? "Disable homework mode" : "Enable homework mode"}
//                   >
//                     <span className="toggle-icon">📚</span>
//                     <span className="toggle-text">Homework Help</span>
//                   </button>
//                   <button 
//                     onClick={toggleMindfulnessMode} 
//                     className={`mindfulness-mode-toggle ${mindfulnessMode ? 'active' : ''}`}
//                     aria-label={mindfulnessMode ? "Disable mindfulness mode" : "Enable mindfulness mode"}
//                     title={mindfulnessMode ? "Disable mindfulness mode" : "Enable mindfulness mode"}
//                   >
//                     <span className="toggle-icon">🧘</span>
//                     <span className="toggle-text">Mindfulness</span>
//                   </button>
//                   <button 
//                     onClick={toggleMotivationalSupport} 
//                     className={`motivational-toggle ${motivationalSupport ? 'active' : ''}`}
//                     aria-label={motivationalSupport ? "Disable motivational support" : "Enable motivational support"}
//                     title={motivationalSupport ? "Disable motivational support" : "Enable motivational support"}
//                   >
//                     <span className="toggle-icon">✨</span>
//                     <span className="toggle-text">Motivation</span>
//                   </button>
//                   <button onClick={handleEmailTranscript} className="email-transcript-btn" data-testid="email-transcript-button">
//                     Email Transcript
//                   </button>
//                   <button onClick={handleCompleteChat} className="complete-chat-btn" data-testid="new-chat-button">
//                     Complete Chat
//                   </button>
//                 </div>
//               </div>

//               {/* Study Assistance Panel */}
//               <div className={`study-assistance-panel ${panelVisible ? 'expanded' : 'collapsed'}`}>
//                 <div className="panel-header">
//                   <h2>Study Assistance</h2>
//                   <button 
//                     className="panel-toggle" 
//                     onClick={togglePanel}
//                     aria-label={panelVisible ? "Collapse panel" : "Expand panel"}
//                   >
//                     {panelVisible ? '−' : '+'}
//                   </button>
//                 </div>

//                 {panelVisible && (
//                   <>
//                     <p>Get help with study techniques, focus building, and time management</p>

//                     <div className="study-prompts-container">
//                       {studyPrompts.map((category, categoryIndex) => (
//                         <div key={categoryIndex} className="prompt-category">
//                           <h3>{category.category}</h3>
//                           <div className="prompt-buttons">
//                             {category.prompts.map((prompt, promptIndex) => (
//                               <button 
//                                 key={promptIndex} 
//                                 className="prompt-button"
//                                 onClick={() => handlePromptClick(prompt)}
//                                 disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                               >
//                                 {prompt.length > 30 ? prompt.substring(0, 27) + '...' : prompt}
//                               </button>
//                             ))}
//                           </div>
//                         </div>
//                       ))}
//                     </div>
//                   </>
//                 )}
//               </div>

//               {/* Critical Thinking Panel - only visible when critical thinking mode is enabled */}
//               {criticalThinkingMode && (
//                 <div className="critical-thinking-panel">
//                   <div className="panel-header">
//                     <h2>Critical Thinking Mode</h2>
//                     <div className="thinking-level-indicator">
//                       {Array.from({ length: 3 }).map((_, index) => (
//                         <span 
//                           key={index} 
//                           className={`level-dot ${thinkingLevel > index ? 'active' : ''}`}
//                           title={`Thinking level ${index + 1}`}
//                         ></span>
//                       ))}
//                     </div>
//                   </div>

//                   <div className="panel-content">
//                     <p>
//                       {thinkingLevel === 0 && "Enable deeper questioning to enhance your critical thinking skills."}
//                       {thinkingLevel === 1 && "Basic questioning enabled. The assistant will ask clarifying questions."}
//                       {thinkingLevel === 2 && "Intermediate questioning enabled. The assistant will challenge assumptions."}
//                       {thinkingLevel === 3 && "Advanced questioning enabled. The assistant will guide deep analysis."}
//                     </p>

//                     <button 
//                       onClick={increaseThinkingLevel} 
//                       className="challenge-thinking-btn"
//                     >
//                       {thinkingLevel === 0 ? "Start Critical Questioning" : "Deepen the Questions"}
//                     </button>

//                     <div className="critical-thinking-prompts">
//                       <h3>Suggested Critical Thinking Prompts:</h3>
//                       <div className="prompt-buttons">
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("What evidence supports my current understanding?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           What evidence supports my current understanding?
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("What alternative perspectives should I consider?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           What alternative perspectives should I consider?
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("What are the implications of this approach?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           What are the implications of this approach?
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("How can I apply this to a real-world situation?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           How can I apply this to a real-world situation?
//                         </button>
//                       </div>
//                     </div>
//                   </div>
//                 </div>
//               )}

//               {/* Homework Help Panel - only visible when homework mode is enabled */}
//               {homeworkMode && (
//                 <div className="homework-help-panel">
//                   <div className="panel-header">
//                     <h2>Homework Help Mode</h2>
//                     <div className="hint-level-indicator">
//                       {Array.from({ length: 3 }).map((_, index) => (
//                         <span 
//                           key={index} 
//                           className={`level-dot ${hintLevel > index ? 'active' : ''}`}
//                           title={`Hint level ${index + 1}`}
//                         ></span>
//                       ))}
//                     </div>
//                   </div>

//                   <div className="panel-content">
//                     <p>
//                       {hintLevel === 0 && "Get step-by-step guidance for your homework without direct answers. The assistant will help you understand the concepts and approach."}
//                       {hintLevel === 1 && "Basic hint provided. The assistant will give general guidance on the approach."}
//                       {hintLevel === 2 && "Specific hint provided. The assistant will help identify the next step."}
//                       {hintLevel === 3 && "Detailed guidance provided. The assistant will break down the solution process."}
//                     </p>

//                     <button 
//                       onClick={requestHint} 
//                       className="request-hint-btn"
//                     >
//                       {hintLevel === 0 ? "Request a Hint" : "Need More Help?"}
//                     </button>

//                     <div className="subject-prompts">
//                       <h3>Subject-Specific Help:</h3>
//                       <div className="prompt-buttons">
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I need help with a math problem. How do I approach it?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Math Problem Help
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I'm working on a writing assignment. How should I structure it?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Writing Assignment Help
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I'm stuck on a science problem. What concepts should I apply?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Science Problem Help
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I need to analyze this text for my assignment. How should I approach it?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Text Analysis Help
//                         </button>
//                       </div>
//                     </div>

//                     <div className="homework-tips">
//                       <h3>Tips for Effective Learning:</h3>
//                       <ul>
//                         <li>Try to solve the problem yourself first before asking for hints</li>
//                         <li>Break down complex problems into smaller, manageable steps</li>
//                         <li>Focus on understanding the concepts, not just getting the answer</li>
//                         <li>Apply what you've learned to similar problems to reinforce understanding</li>
//                       </ul>
//                     </div>
//                   </div>
//                 </div>
//               )}

//               {/* Mindfulness Panel - only visible when mindfulness mode is enabled */}
//               {mindfulnessMode && (
//                 <div className="mindfulness-panel">
//                   <div className="panel-header">
//                     <h2>Mindfulness Exercises</h2>
//                     <div className="mindfulness-level-indicator">
//                       {Array.from({ length: 3 }).map((_, index) => (
//                         <span 
//                           key={index} 
//                           className={`level-dot ${mindfulnessLevel > index ? 'active' : ''}`}
//                           title={`Mindfulness level ${index + 1}`}
//                         ></span>
//                       ))}
//                     </div>
//                   </div>

//                   <div className="panel-content">
//                     <p>
//                       {mindfulnessLevel === 0 && "Mindfulness exercises can help improve focus, reduce stress, and enhance learning. Choose an exercise to get started."}
//                       {mindfulnessLevel === 1 && "Basic mindfulness practice initiated. The assistant will guide you through a simple exercise."}
//                       {mindfulnessLevel === 2 && "Intermediate mindfulness practice initiated. The assistant will guide you through a more focused exercise."}
//                       {mindfulnessLevel === 3 && "Advanced mindfulness practice initiated. The assistant will guide you through a comprehensive exercise."}
//                     </p>

//                     <button 
//                       onClick={requestMindfulnessExercise} 
//                       className="request-mindfulness-btn"
//                     >
//                       {mindfulnessLevel === 0 ? "Start Mindfulness Exercise" : "Try Different Exercise"}
//                     </button>

//                     <div className="mindfulness-categories">
//                       <h3>Exercise Types:</h3>
//                       <div className="prompt-buttons">
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you guide me through a quick breathing exercise to help me focus?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Breathing Exercise (1-2 min)
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I need a quick body scan meditation to release tension. Can you guide me?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Body Scan (2-3 min)
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you guide me through a visualization exercise for studying?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Visualization (3-5 min)
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("I'm feeling overwhelmed. Can you guide me through a grounding exercise?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Grounding Exercise (1-2 min)
//                         </button>
//                       </div>
//                     </div>

//                     <div className="mindfulness-benefits">
//                       <h3>Benefits for Studying:</h3>
//                       <ul>
//                         <li>Improved focus and concentration</li>
//                         <li>Reduced stress and anxiety</li>
//                         <li>Enhanced memory and retention</li>
//                         <li>Better emotional regulation</li>
//                         <li>Increased self-awareness and metacognition</li>
//                       </ul>
//                     </div>
//                   </div>
//                 </div>
//               )}

//               {/* Motivational Support Panel - only visible when motivational support is enabled */}
//               {motivationalSupport && (
//                 <div className="motivational-panel">
//                   <div className="panel-header">
//                     <h2>Motivational Support</h2>
//                   </div>

//                   <div className="panel-content">
//                     <p>
//                       Need a boost? Select the type of motivational support that would help you most right now.
//                     </p>

//                     <div className="mood-selector">
//                       <h3>How are you feeling about your studies?</h3>
//                       <div className="mood-buttons">
//                         <button 
//                           className="mood-button"
//                           onClick={() => requestMotivation('general')}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           <span className="mood-icon">😊</span>
//                           <span>Just need a boost</span>
//                         </button>
//                         <button 
//                           className="mood-button"
//                           onClick={() => requestMotivation('procrastination')}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           <span className="mood-icon">😴</span>
//                           <span>Procrastinating</span>
//                         </button>
//                         <button 
//                           className="mood-button"
//                           onClick={() => requestMotivation('burnout')}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           <span className="mood-icon">😩</span>
//                           <span>Burned out</span>
//                         </button>
//                         <button 
//                           className="mood-button"
//                           onClick={() => requestMotivation('setback')}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           <span className="mood-icon">😔</span>
//                           <span>Had a setback</span>
//                         </button>
//                         <button 
//                           className="mood-button"
//                           onClick={() => requestMotivation('longTerm')}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           <span className="mood-icon">🔮</span>
//                           <span>Need long-term motivation</span>
//                         </button>
//                       </div>
//                     </div>

//                     <div className="motivation-prompts">
//                       <h3>Motivational Prompts:</h3>
//                       <div className="prompt-buttons">
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you share an inspiring quote related to learning and perseverance?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Inspirational Quote
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you share a short success story of someone who overcame academic challenges?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Success Story
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you help me reframe my negative thoughts about studying into positive ones?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Positive Reframing
//                         </button>
//                         <button 
//                           className="prompt-button"
//                           onClick={() => handleSendMessage("Can you help me connect my current studies to my long-term goals?")}
//                           disabled={loading || wsStatus !== WS_STATUS.OPEN || !sessionId}
//                         >
//                           Goal Connection
//                         </button>
//                       </div>
//                     </div>
//                   </div>
//                 </div>
//               )}

//               {/* Context Tracking Panel */}
//               <ContextPanel 
//                 messages={wsMessages} 
//                 onContextUpdate={handleContextUpdate} 
//               />

//               {messageGroups.map((group) => (
//                 <div key={group.id} className={`message-group ${group.sender}`}>
//                   <AvatarIcon 
//                     type={group.sender} 
//                     animated={group.sender === 'ai'} 
//                     isTyping={group.sender === 'ai' && isTyping}
//                   />
//                   <div className="messages">
//                     {group.messages.map((msg, index) => (
//                       <ChatBubble 
//                         key={msg.id || `${group.id}-${index}`} 
//                         sender={msg.sender} 
//                         message={msg.message}
//                         onClick={handleBubbleClick}
//                         expanded={expandedMessage === msg.message}
//                         isContextAware={msg.sender === 'ai' && isContextAware && contextTags.length > 0}
//                         isCriticalThinking={msg.sender === 'ai' && criticalThinkingMode && thinkingLevel > 0}
//                         isHomeworkHelp={msg.sender === 'ai' && homeworkMode && hintLevel > 0}
//                         isMindfulness={msg.sender === 'ai' && mindfulnessMode && mindfulnessLevel > 0}
//                         isMotivational={msg.sender === 'ai' && motivationalSupport}
//                         data-testid={msg.sender === 'ai' ? 'ai-message' : 'user-message'}
//                       />
//                     ))}
//                   </div>
//                 </div>
//               ))}

//               {/* Typing indicator */}
//               {isTyping && (
//                 <div className="message-group ai typing-indicator">
//                   <AvatarIcon type="ai" animated={true} isTyping={true} />
//                   <div className="messages">
//                     <ChatBubble 
//                       sender="ai" 
//                       message="Thinking..." 
//                       isTyping={true}
//                       isContextAware={isContextAware && contextTags.length > 0}
//                       isCriticalThinking={criticalThinkingMode && thinkingLevel > 0}
//                       isHomeworkHelp={homeworkMode && hintLevel > 0}
//                       isMindfulness={mindfulnessMode && mindfulnessLevel > 0}
//                       isMotivational={motivationalSupport}
//                     />
//                   </div>
//                 </div>
//               )}

//               {(loading || wsStatus === WS_STATUS.CONNECTING) && <LoadingIndicator data-testid="loading-indicator" />}
//               {wsError && (
//                 <div className="error-message" data-testid="error-message">
//                   Connection error: {wsError}. Please refresh the page.
//                 </div>
//               )}
//             </div>
//             <MessageInput
//               onSend={handleSendMessage}
//               aria-label="Type your message"
//               sendButtonAriaLabel="Send message"
//             />
//           </div>
//         </section>
//       </main>
//     </>
//   );
// };

// export default ChatPage;
