import React, { useState, useEffect } from 'react';
import './ContextPanel.css';

const ContextPanel = ({ messages, onContextUpdate }) => {
  const [contextTags, setContextTags] = useState([]);
  const [showPanel, setShowPanel] = useState(false);

  // Extract context from messages whenever messages change
  useEffect(() => {
    if (messages.length > 0) {
      // Simple context extraction logic - in a real app, this would be more sophisticated
      // and potentially done on the backend
      const extractedTags = extractContextTags(messages);
      setContextTags(extractedTags);
    }
  }, [messages]);

  // Simple context extraction from messages
  const extractContextTags = (messages) => {
    const tags = new Set();
    const keywordMap = {
      'exam': 'Exam Preparation',
      'test': 'Test Preparation',
      'essay': 'Essay Writing',
      'paper': 'Paper Writing',
      'project': 'Project Management',
      'homework': 'Homework',
      'math': 'Mathematics',
      'science': 'Science',
      'history': 'History',
      'english': 'English',
      'language': 'Language Learning',
      'programming': 'Programming',
      'computer': 'Computer Science',
      'biology': 'Biology',
      'chemistry': 'Chemistry',
      'physics': 'Physics',
      'focus': 'Focus Improvement',
      'distract': 'Distraction Management',
      'schedule': 'Scheduling',
      'time': 'Time Management',
      'procrastination': 'Procrastination',
      'motivation': 'Motivation',
      'stress': 'Stress Management',
      'anxiety': 'Anxiety Management',
      'memory': 'Memory Techniques',
      'note': 'Note Taking',
      'read': 'Reading Strategies',
      'pomodoro': 'Pomodoro Technique',
      'spaced': 'Spaced Repetition',
      'recall': 'Active Recall',
      'deadline': 'Deadline Management'
    };

    // Look for keywords in the last 5 user messages
    const userMessages = messages
      .filter(msg => msg.sender === 'user')
      .slice(-5)
      .map(msg => msg.message.toLowerCase());

    userMessages.forEach(message => {
      Object.keys(keywordMap).forEach(keyword => {
        if (message.includes(keyword)) {
          tags.add(keywordMap[keyword]);
        }
      });
    });

    return Array.from(tags).slice(0, 5); // Limit to 5 tags
  };

  // Remove a context tag
  const removeTag = (tag) => {
    const updatedTags = contextTags.filter(t => t !== tag);
    setContextTags(updatedTags);
    if (onContextUpdate) {
      onContextUpdate(updatedTags);
    }
  };

  // Add a custom context tag
  const addCustomTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!contextTags.includes(newTag)) {
        const updatedTags = [...contextTags, newTag].slice(0, 5); // Limit to 5 tags
        setContextTags(updatedTags);
        if (onContextUpdate) {
          onContextUpdate(updatedTags);
        }
      }
      e.target.value = '';
    }
  };

  // Toggle panel visibility
  const togglePanel = () => {
    setShowPanel(!showPanel);
  };

  return (
    <div className={`context-panel ${showPanel ? 'expanded' : 'collapsed'}`}>
      <div className="context-panel-header" onClick={togglePanel}>
        <h3>Context Tracking</h3>
        <button className="toggle-button">
          {showPanel ? '−' : '+'}
        </button>
      </div>
      
      {showPanel && (
        <div className="context-panel-content">
          <p className="context-description">
            The assistant is tracking these topics to provide context-aware responses:
          </p>
          
          <div className="context-tags">
            {contextTags.length > 0 ? (
              contextTags.map((tag, index) => (
                <div key={index} className="context-tag">
                  <span>{tag}</span>
                  <button 
                    className="remove-tag" 
                    onClick={() => removeTag(tag)}
                    aria-label={`Remove ${tag} context`}
                  >
                    ×
                  </button>
                </div>
              ))
            ) : (
              <p className="no-context">No context detected yet. Start chatting to build context.</p>
            )}
          </div>
          
          <div className="add-context">
            <input 
              type="text" 
              placeholder="Add custom context (press Enter)" 
              onKeyPress={addCustomTag}
              aria-label="Add custom context"
            />
          </div>
          
          <p className="context-help">
            <small>
              Add custom context or remove irrelevant items to help the assistant understand your needs better.
            </small>
          </p>
        </div>
      )}
    </div>
  );
};

export default ContextPanel;