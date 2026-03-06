// src/pages/ProgressChallengeDetail.jsx
import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { getChallengeDetail, markChallengeProgress } from '../services/api';

const ProgressChallengeDetail = () => {
  const { id } = useParams();
  const [challenge, setChallenge] = useState(null);

  useEffect(() => {
    const fetchDetail = async () => {
      const data = await getChallengeDetail(id);
      setChallenge(data);
    };
    fetchDetail();
  }, [id]);

  const handleMark = async () => {
    await markChallengeProgress(id);
    alert('Progress marked for today!');
  };

  if (!challenge) return <div className="p-6">Loading...</div>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">{challenge.name}</h1>
      <p>{challenge.description}</p>
      <p className="mt-2">Progress: {challenge.completed_days}/{challenge.total_days} days ({challenge.percent_complete}%)</p>
      <p>Status Today: {challenge.today_status}</p>
      <button
        onClick={handleMark}
        className="mt-4 bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
      >
        Mark Today as Completed
      </button>
    </div>
  );
};

export default ProgressChallengeDetail;
