import React, { useEffect, useState } from 'react';
import axios from 'axios';

const StudyGroupList = ({ boardId, onSelectGroup }) => {
  const [groups, setGroups] = useState([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');

  useEffect(() => {
    if (!boardId) return;
    axios.get(`/api/community/boards/${boardId}/study-groups/`)
      .then(res => setGroups(res.data));
  }, [boardId]);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!name) return;
    await axios.post(`/api/community/boards/${boardId}/study-groups/`, { name, description });
    setName('');
    setDescription('');
    // reload list
    const res = await axios.get(`/api/community/boards/${boardId}/study-groups/`);
    setGroups(res.data);
  };

  return (
    <div>
      <h3>Study Groups</h3>
      <form onSubmit={handleCreate} style={{ marginBottom: 16 }}>
        <input
          type="text"
          value={name}
          placeholder="Group name"
          onChange={e => setName(e.target.value)}
          required
        />
        <input
          type="text"
          value={description}
          placeholder="Group description"
          onChange={e => setDescription(e.target.value)}
        />
        <button type="submit">Create Group</button>
      </form>
      <ul>
        {groups.map(group => (
          <li key={group.id} onClick={() => onSelectGroup(group)} style={{ cursor: 'pointer', marginBottom: 8 }}>
            <strong>{group.name}</strong> — {group.description}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default StudyGroupList;