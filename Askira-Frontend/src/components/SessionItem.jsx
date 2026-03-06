// src/components/SessionItem.jsx
import React from 'react';

const SessionItem = ({ session }) => {
  return (
    <div className="border rounded p-3 mb-2 bg-gray-50">
      <p className="text-sm font-medium">Date: {session.date}</p>
      <p className="text-sm">Duration: {session.duration} mins</p>
      <p className="text-sm text-gray-600">{session.notes || 'No notes provided.'}</p>
    </div>
  );
};

export default SessionItem;
