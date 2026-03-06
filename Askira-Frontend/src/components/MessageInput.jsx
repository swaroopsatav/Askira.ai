import React, { useState } from 'react';
import './MessageInput.css';

const MessageInput = ({ onSendMessage }) => {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    if (!message.trim()) return;
    onSendMessage(message);
    setMessage('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-boxform">
      <textarea
        className="form-control p-0 ps-0 pe-0"
        placeholder="Message Askira"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        onKeyDown={handleKeyDown}
        rows={2}
      />
      <div className="w-100 mt-3 d-flex justify-content-between">
        <button className="btn-rounded add-btn" type="button">
          <input type="file" style={{ display: 'none' }} />
          <img src="/img/add.png" alt="add" />
        </button>
        <div className="d-flex align-items-center gap-3">
          <button className="btn-rounded add-btn" type="button">
            <img src="/img/voice.png" alt="voice" />
          </button>
          <button
            className="btn-rounded add-btn"
            type="button"
            onClick={handleSend}
          >
            <img src="/img/submit.png" alt="submit" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default MessageInput;