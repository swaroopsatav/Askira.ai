import React, { useState, useEffect } from 'react';
import './AvatarIcon.css';

const AvatarIcon = ({ type = 'ai', animated = false, isTyping = false }) => {
  const [blinking, setBlinking] = useState(false);
  const [talking, setTalking] = useState(false);

  // Set up blinking animation for AI avatar
  useEffect(() => {
    if (animated && type === 'ai') {
      // Random blinking interval
      const blinkInterval = setInterval(() => {
        setBlinking(true);
        setTimeout(() => setBlinking(false), 200); // Blink duration
      }, Math.random() * 3000 + 2000); // Random interval between 2-5 seconds

      // Talking animation when typing
      if (isTyping) {
        const talkInterval = setInterval(() => {
          setTalking(prev => !prev);
        }, 300);
        return () => {
          clearInterval(blinkInterval);
          clearInterval(talkInterval);
        };
      }

      return () => clearInterval(blinkInterval);
    }
  }, [animated, type, isTyping]);

  const className = `avatar ${animated ? 'animated' : ''} ${type}`;

  if (type === 'user') {
    return (
      <div className={className}>
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="user-avatar">
          <path 
            d="M12 12C14.7614 12 17 9.76142 17 7C17 4.23858 14.7614 2 12 2C9.23858 2 7 4.23858 7 7C7 9.76142 9.23858 12 12 12Z" 
            fill="#90CAF9" 
            className="user-head"
          />
          <path 
            d="M12 14C7.58172 14 4 17.5817 4 22H20C20 17.5817 16.4183 14 12 14Z" 
            fill="#90CAF9" 
            className="user-body"
          />
        </svg>
      </div>
    );
  }

  // AI avatar - friendly and animated face
  return (
    <div className={className}>
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" className="ai-avatar">
        <circle cx="12" cy="12" r="10" fill="#64B5F6" className="ai-face" />

        {/* Eyes - with blinking animation */}
        <circle 
          cx="8.5" 
          cy="10" 
          r="1.5" 
          fill="white" 
          className={`ai-eye left ${blinking ? 'blinking' : ''}`}
        />
        <circle 
          cx="15.5" 
          cy="10" 
          r="1.5" 
          fill="white" 
          className={`ai-eye right ${blinking ? 'blinking' : ''}`}
        />

        {/* Smile - with talking animation */}
        <path 
          d={talking ? "M8.5 15.5C10 17 14 17 15.5 15.5" : "M8.5 15C9.5 16.5 11.5 17.5 12 17.5C12.5 17.5 14.5 16.5 15.5 15"}
          stroke="white" 
          strokeWidth="1.5" 
          strokeLinecap="round" 
          className="ai-mouth"
        />
      </svg>
    </div>
  );
};

export default AvatarIcon;
