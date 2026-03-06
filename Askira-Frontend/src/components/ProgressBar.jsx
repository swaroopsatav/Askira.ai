// src/components/ProgressBar.jsx
import React from 'react';

const ProgressBar = ({ percent }) => {
  return (
    <div className="w-full bg-gray-200 rounded-full h-4">
      <div
        className="bg-green-500 h-4 rounded-full text-xs text-center text-white"
        style={{ width: `${percent}%` }}
      >
        {percent}%
      </div>
    </div>
  );
};

export default ProgressBar;
