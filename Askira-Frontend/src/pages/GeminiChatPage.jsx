import React, { useState, useEffect, useRef } from 'react';
import { geminiChatAPI } from "../utils/api.js";
import { useAuth } from '../contexts/AuthContext';
import Header from '../components/Header';
import ChatMessage from '../components/ChatMessage';
import MessageInput from '../components/MessageInput';
import MindfulnessModal from '../components/MindfulnessModal';

const STUDY_ASSISTANCE_OPTIONS = {
  STUDY_TECHNIQUES: 'Study Techniques',
  FOCUS_BUILDING: 'Focus Building',
  TIME_MANAGEMENT: 'Time Management',
  MINDFULNESS: 'Mindfulness Exercise'
};

const GeminiChatPage = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const { currentUser } = useAuth();
  const [sessionLoading, setSessionLoading] = useState(true);
  const messagesEndRef = useRef(null);
  const [mindfulnessOpen, setMindfulnessOpen] = useState(false);
  const [selectedAssistance, setSelectedAssistance] = useState('');
  const [showAssistanceOptions, setShowAssistanceOptions] = useState(false);

  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  useEffect(() => {
    let isMounted = true;
    const startSession = async () => {
      if (!currentUser) {
        console.log('No current user, not starting session');
        return;
      }
      console.log('Starting new chat session...');
      setSessionLoading(true);
      setLoading(true);
      try {
        const response = await geminiChatAPI.startSession();
        if (!isMounted) return;
        console.log('Session started with ID:', response.data.session_id);
        setSessionId(response.data.session_id);
        setMessages([]);
      } catch (error) {
        if (!isMounted) return;
        console.error('Error in startSession:', error);
        let errorMessage = 'Failed to start chat session. ';
        if (error.response) {
          console.error('Server error response:', error.response);
          errorMessage += `\nStatus: ${error.response.status} ${error.response.statusText}\n`;
          if (error.response.status === 401) {
            errorMessage += 'Authentication required. Please log in again.';
          } else if (error.response.status === 403) {
            errorMessage += 'You do not have permission to start a chat session.';
          } else if (error.response.data) {
            errorMessage += `\n${JSON.stringify(error.response.data, null, 2)}`;
          }
        } else if (error.request) {
          console.error('No response received:', error.request);
          errorMessage += 'No response from server. Please check your internet connection and try again.';
        } else {
          console.error('Request setup error:', error.message);
          errorMessage += error.message || 'An unknown error occurred';
        }
        setMessages(prev => [...prev, {
          sender: 'system',
          message: errorMessage,
          isError: true
        }]);
      } finally {
        if (isMounted) {
          setSessionLoading(false);
          setLoading(false);
        }
      }
    };
    startSession();
    return () => {
      isMounted = false;
    };
  }, [currentUser]);

  const handleSendMessage = async (input) => {
    if (!input.trim() || !sessionId) return;
    if (input.trim() === '/mindfulness') {
      setMindfulnessOpen(true);
      setMessages((prev) => [
        ...prev,
        { sender: 'user', message: input },
        { sender: 'model', message: "Let's take a moment for mindfulness. Please follow the exercise." }
      ]);
      return;
    }
    const message = input;
    setMessages((prev) => [...prev, { sender: 'user', message }]);
    setLoading(true);
    try {
      const response = await geminiChatAPI.sendMessage(message, sessionId);
      const data = response.data;
      if (data.reply) {
        setMessages((prev) => [...prev, { sender: 'model', message: data.reply }]);
      } else if (data.error) {
        setMessages((prev) => [...prev, { sender: 'model', message: 'Error: ' + data.error }]);
      }
    } catch (error) {
      setMessages((prev) => [...prev, { sender: 'model', message: 'Failed to send message. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleEmailTranscript = async () => {
    if (!sessionId) return;
    try {
      await geminiChatAPI.emailTranscript(sessionId);
      alert('Transcript sent to your email!');
    } catch (error) {
      alert('Failed to send transcript. Please try again.');
    }
  };

  const handleStudyAssistance = async (option) => {
    if (!sessionId) return;
    let prompt = '';
    switch (option) {
      case STUDY_ASSISTANCE_OPTIONS.STUDY_TECHNIQUES:
        prompt = "Can you suggest some effective study techniques for my current subject?";
        break;
      case STUDY_ASSISTANCE_OPTIONS.FOCUS_BUILDING:
        prompt = "I'm having trouble focusing. Can you help me with some focus-building exercises?";
        break;
      case STUDY_ASSISTANCE_OPTIONS.TIME_MANAGEMENT:
        prompt = "I need help managing my study time better. Can you provide some time management strategies?";
        break;
      case STUDY_ASSISTANCE_OPTIONS.MINDFULNESS:
        setMindfulnessOpen(true);
        return;
      default:
        return;
    }
    setSelectedAssistance(option);
    setShowAssistanceOptions(false);
    await handleSendMessage(prompt);
  };

  return (
    <div className="d-flex flex-column min-vh-100">
      <Header />
      <main className="flex-grow-1 d-flex flex-column" style={{ marginTop: '60px' }}>
        <section className="flex-grow-1 d-flex flex-column">
          <div className="container-fluid h-100 px-4 py-3">
            <div className="chat-container flex-grow-1 d-flex flex-column" style={{ height: 'calc(100vh - 200px)' }}>
              <ul className="messages-main flex-grow-1 overflow-auto mb-3">
                {messages.length === 0 && !sessionLoading && (
                  <div className="welcome-message text-center">
                    <h2 className="mb-3">Welcome to Askira AI</h2>
                    <p className="text-muted">I'm here to help you with your studies. How can I assist you today?</p>
                  </div>
                )}
                {messages.map((msg, idx) => (
                  <li
                    key={idx}
                    className={
                      msg.sender === 'user'
                        ? 'to-message d-flex flex-column align-items-end'
                        : 'from-message d-flex flex-column align-items-start'
                    }
                  >
                    <div className={
                      msg.sender === 'user'
                        ? 'd-flex gap-3 align-items-end'
                        : 'd-flex gap-3 align-items-start'
                    }>
                      {msg.sender === 'user' ? (
                        <>
                          <div className="pro-contents">
                            <ChatMessage message={msg.message} sender={msg.sender} />
                          </div>
                          <div className="pro-images" style={{ height: '35px' }}>
                            <img src="/img/user1.png" alt="User" className="rounded-circle" style={{ width: '30px', height: '30px' }} />
                          </div>
                        </>
                      ) : (
                        <>
                          <div className="pro-images">
                            <img src="/img/ai1.png" alt="AI" className="rounded-circle" style={{ width: '40px', height: '40px' }} />
                          </div>
                          <div className="pro-contents">
                            <ChatMessage message={msg.message} sender={msg.sender} />
                          </div>
                        </>
                      )}
                    </div>
                  </li>
                ))}
                <div ref={messagesEndRef} />
              </ul>
              {sessionLoading && (
                <div className="text-center text-muted py-2">Starting Gemini session...</div>
              )}
            </div>
          </div>
        </section>

        <section className="chat-input-section bg-grad py-3">
          <div className="container-fluid px-4">
            <div className="row g-0">
              <div className="col-12">
                <div className="input-container position-relative">
                  <MessageInput onSendMessage={handleSendMessage} />
                  <button
                    className="btn btn-link position-absolute study-assist-btn"
                    onClick={() => setShowAssistanceOptions(!showAssistanceOptions)}
                    title="Study Assistance"
                  >
                    <i className="fas fa-graduation-cap"></i>
                  </button>
                  {showAssistanceOptions && (
                    <div className="assistance-options">
                      {Object.values(STUDY_ASSISTANCE_OPTIONS).map((option) => (
                        <button
                          key={option}
                          className="assistance-option"
                          onClick={() => handleStudyAssistance(option)}
                          disabled={!sessionId || sessionLoading}
                        >
                          {option}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                <div className="mt-2 text-end">
                  <button
                    className="btn btn-sm btn-outline-secondary"
                    onClick={handleEmailTranscript}
                    disabled={!sessionId || sessionLoading}
                  >
                    Email Transcript
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      <MindfulnessModal open={mindfulnessOpen} onClose={() => setMindfulnessOpen(false)} />

      {/* ✅ FIXED: Removed jsx={true} */}
      <style>{`
        .chat-container {
          position: relative;
          background-color: #f8f9fa;
          border-radius: 8px;
          box-shadow: 0 2px 4px rgba(0,0,0,0.05);
          width: 100%;
        }
        .messages-main {
          padding: 1rem;
          scroll-behavior: smooth;
          width: 100%;
        }
        .chat-input-section {
          border-top: 1px solid #e9ecef;
          background: linear-gradient(to bottom, #ffffff, #f8f9fa);
          width: 100%;
        }
        .pro-images img {
          object-fit: cover;
          border: 2px solid #fff;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .pro-contents {
          max-width: 80%;
        }
        .input-container {
          position: relative;
        }
        .study-assist-btn {
          position: absolute;
          right: 60px;
          top: 50%;
          transform: translateY(-50%);
          color: #6c757d;
          padding: 0.25rem;
          z-index: 10;
        }
        .study-assist-btn:hover {
          color: #0d6efd;
        }
        .assistance-options {
          position: absolute;
          bottom: 100%;
          right: 0;
          background: white;
          border-radius: 8px;
          box-shadow: 0 2px 8px rgba(0,0,0,0.1);
          padding: 0.5rem;
          margin-bottom: 0.5rem;
          z-index: 1000;
          min-width: 200px;
        }
        .assistance-option {
          display: block;
          width: 100%;
          text-align: left;
          padding: 0.5rem 1rem;
          border: none;
          background: none;
          color: #212529;
          font-size: 0.9rem;
          cursor: pointer;
          transition: background-color 0.2s;
        }
        .assistance-option:hover {
          background-color: #f8f9fa;
        }
        .assistance-option:disabled {
          color: #6c757d;
          cursor: not-allowed;
        }
        @media (max-width: 768px) {
          .container-fluid {
            padding-left: 1rem;
            padding-right: 1rem;
          }
          .chat-container {
            height: calc(100vh - 180px) !important;
          }
          .pro-contents {
            max-width: 90%;
          }
          .assistance-options {
            right: 0;
            left: 0;
            min-width: unset;
          }
        }
        .welcome-message {
          padding: 2rem;
          margin: 2rem auto;
          max-width: 600px;
          background: rgba(255, 255, 255, 0.9);
          border-radius: 12px;
          box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        }
        .welcome-message h2 {
          color: #2c3e50;
          font-size: 1.8rem;
          font-weight: 600;
        }
        .welcome-message p {
          font-size: 1.1rem;
          line-height: 1.6;
        }
        @media (max-width: 768px) {
          .welcome-message {
            padding: 1.5rem;
            margin: 1rem;
          }
          .welcome-message h2 {
            font-size: 1.5rem;
          }
          .welcome-message p {
            font-size: 1rem;
          }
        }
      `}</style>
    </div>
  );
};

export default GeminiChatPage;
