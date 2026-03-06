import React, { useState } from 'react';
import axios from 'axios';

const NewPost = ({ topicId, onPostCreated }) => {
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  if (!topicId) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!message.trim()) {
      setError('Message cannot be empty.');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      // You may need to include authorization headers here
      await axios.post(`/api/community/topics/${topicId}/posts/`, { message });
      setMessage('');
      if (onPostCreated) onPostCreated();
    } catch (err) {
      setError('Failed to create post. Please try again.');
    }
    setSubmitting(false);
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginTop: '1.5rem' }}>
      <textarea
        value={message}
        onChange={e => setMessage(e.target.value)}
        placeholder="Write your reply..."
        rows={3}
        style={{ width: '100%', marginBottom: 8 }}
      />
      {error && <div style={{ color: 'red', marginBottom: 8 }}>{error}</div>}
      <button type="submit" disabled={submitting || !message.trim()}>
        {submitting ? 'Posting...' : 'Post Reply'}
      </button>
    </form>
  );
};

export default NewPost;