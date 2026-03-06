import React, { useState, useEffect } from 'react';
import './ChatBubble.css';

const ChatBubble = ({ 
  sender, 
  message, 
  isTyping = false, 
  onClick = null, 
  expanded = false, 
  isContextAware = false,
  isCriticalThinking = false,
  isHomeworkHelp = false,
  isMindfulness = false,
  isMotivational = false
}) => {
  const [localExpanded, setLocalExpanded] = useState(false);
  const [animationComplete, setAnimationComplete] = useState(false);

  // Determine the CSS classes for the bubble
  const bubbleClass = `bubble ${sender} ${isTyping ? 'typing' : ''} ${expanded || localExpanded ? 'expanded' : ''} ${isContextAware ? 'context-aware' : ''} ${isCriticalThinking ? 'critical-thinking' : ''} ${isHomeworkHelp ? 'homework-help' : ''} ${isMindfulness ? 'mindfulness' : ''} ${isMotivational ? 'motivational' : ''}`;

  // Handle animation completion
  useEffect(() => {
    const timer = setTimeout(() => {
      setAnimationComplete(true);
    }, 500); // Match this with the animation duration

    return () => clearTimeout(timer);
  }, []);

  // Handle click on the bubble
  const handleClick = () => {
    if (onClick) {
      onClick(message, sender);
    } else {
      // Default behavior: toggle expanded state
      setLocalExpanded(!localExpanded);
    }
  };

  return (
    <div 
      className={bubbleClass} 
      onClick={handleClick}
      style={{ 
        animationPlayState: animationComplete ? 'paused' : 'running',
        opacity: animationComplete ? 1 : null // Ensure full opacity after animation
      }}
    >
      <p>{message}</p>
    </div>
  );
};

export default ChatBubble;
