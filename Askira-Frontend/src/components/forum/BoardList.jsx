import React, { useEffect, useState } from 'react';
import axios from 'axios';

const BoardList = () => {
  const [boards, setBoards] = useState([]);

  useEffect(() => {
    axios.get('/api/community/boards/').then(res => setBoards(res.data));
  }, []);

  return (
    <div>
      <h2>Genie’s Circle Community Boards</h2>
      <ul>
        {boards.map(board => (
          <li key={board.id}>{board.name}: {board.description}</li>
        ))}
      </ul>
    </div>
  );
};

export default BoardList;