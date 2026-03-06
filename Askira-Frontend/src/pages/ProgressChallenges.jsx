// src/pages/ProgressChallenges.jsx
import React, { useEffect, useState } from 'react';
import { getAvailableChallenges, joinChallenge } from '../services/api';

const ProgressChallenges = () => {
  const [challenges, setChallenges] = useState([]);

  useEffect(() => {
    const fetchChallenges = async () => {
      const data = await getAvailableChallenges();
      setChallenges(data);
    };
    fetchChallenges();
  }, []);

  const handleJoin = async (id) => {
    await joinChallenge(id);
    alert('Challenge joined!');
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Available Challenges</h1>
      <ul className="space-y-4">
        {challenges.map((ch) => (
          <li key={ch.id} className="p-4 border rounded shadow-sm flex justify-between items-center">
            <div>
              <h2 className="text-lg font-semibold">{ch.name}</h2>
              <p>{ch.description}</p>
            </div>
            <button
              onClick={() => handleJoin(ch.id)}
              className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
            >
              Join
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ProgressChallenges;
