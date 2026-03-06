// src/components/ChallengeCard.jsx
import React from 'react';
import { Link } from 'react-router-dom';
import ProgressBar from './ProgressBar';

const ChallengeCard = ({ challenge }) => {
  return (
    <div className="border rounded-lg shadow p-4 bg-white">
      <h2 className="text-xl font-bold mb-1">{challenge.name}</h2>
      <p className="text-sm text-gray-600 mb-2">{challenge.description}</p>
      <ProgressBar percent={challenge.percent_complete} />
      <div className="flex justify-between items-center mt-3">
        <p className="text-sm">{challenge.completed_days}/{challenge.total_days} days</p>
        <Link to={`/challenge/${challenge.id}`} className="text-blue-600 hover:underline text-sm">
          View Details
        </Link>
      </div>
    </div>
  );
};

export default ChallengeCard;
