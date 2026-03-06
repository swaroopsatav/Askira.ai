import React, { useEffect, useState } from 'react';
import axios from 'axios';

const StudyGroupDetails = ({ group }) => {
  const [joined, setJoined] = useState(false);

  useEffect(() => {
    setJoined(group.members.some(m => m.user === window.currentUserId)); // Adjust as per your auth context
  }, [group]);

  const joinGroup = async () => {
    await axios.post(`/api/community/boards/${group.board}/study-groups/${group.id}/join/`);
    setJoined(true);
  };

  const leaveGroup = async () => {
    await axios.post(`/api/community/boards/${group.board}/study-groups/${group.id}/leave/`);
    setJoined(false);
  };

  return (
    <div>
      <h4>{group.name}</h4>
      <p>{group.description}</p>
      <div>
        {joined ? (
          <button onClick={leaveGroup}>Leave Group</button>
        ) : (
          <button onClick={joinGroup}>Join Group</button>
        )}
      </div>
      <h5>Members:</h5>
      <ul>
        {group.members.map(member =>
          <li key={member.id}>{member.user_username} ({member.role})</li>
        )}
      </ul>
    </div>
  );
};

export default StudyGroupDetails;