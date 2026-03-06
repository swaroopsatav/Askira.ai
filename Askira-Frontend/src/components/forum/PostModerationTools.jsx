import React, { useState } from 'react';
import axios from 'axios';

const PostModerationTools = ({ post, isModerator, onEdit, onDelete, onFlag }) => {
  const [showFlag, setShowFlag] = useState(false);
  const [flagReason, setFlagReason] = useState('');

  const handleFlag = async () => {
    await axios.post(`/api/community/posts/${post.id}/flag/`, { reason: flagReason });
    setShowFlag(false);
    setFlagReason('');
    if (onFlag) onFlag();
  };

  return (
    <div style={{ marginTop: 8 }}>
      {isModerator && (
        <>
          <button onClick={onEdit}>Edit</button>
          <button onClick={onDelete} style={{ color: 'red' }}>Delete</button>
        </>
      )}
      <button onClick={() => setShowFlag(!showFlag)}>Flag</button>
      {showFlag && (
        <div>
          <input
            type="text"
            value={flagReason}
            onChange={e => setFlagReason(e.target.value)}
            placeholder="Reason for flagging"
          />
          <button onClick={handleFlag}>Submit Flag</button>
        </div>
      )}
    </div>
  );
};

export default PostModerationTools;