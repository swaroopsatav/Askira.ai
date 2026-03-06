import React, { useEffect, useState } from 'react';
import axios from 'axios';

const TopicList = ({ boardId, onSelectTopic }) => {
  const [topics, setTopics] = useState([]);
  const [search, setSearch] = useState('');

  useEffect(() => {
    if (!boardId) return;
    axios
      .get(`/api/community/boards/${boardId}/topics/`, {
        params: search ? { search } : {},
      })
      .then((res) => setTopics(res.data))
      .catch(() => setTopics([]));
  }, [boardId, search]);

  if (!boardId) return <div>Please select a board to view topics.</div>;

  return (
    <div>
      <h3>Topics</h3>
      <input
        type="text"
        placeholder="Search topics..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        style={{ marginBottom: '1rem', width: '100%' }}
      />
      <ul>
        {topics.length === 0 && <li>No topics found.</li>}
        {topics.map((topic) => (
          <li
            key={topic.id}
            style={{
              fontWeight: topic.pinned ? 'bold' : 'normal',
              cursor: 'pointer',
              marginBottom: '0.5rem',
            }}
            onClick={() => onSelectTopic(topic)}
          >
            {topic.title} {topic.pinned && <span>📌</span>}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default TopicList;