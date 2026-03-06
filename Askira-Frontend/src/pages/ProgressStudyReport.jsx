// src/pages/ProgressStudyReport.jsx
import React, { useEffect, useState } from 'react';
import { getStudyReport } from '../services/api';

const ProgressStudyReport = () => {
  const [report, setReport] = useState(null);

  useEffect(() => {
    const fetchReport = async () => {
      const data = await getStudyReport();
      setReport(data);
    };
    fetchReport();
  }, []);

  if (!report) return <div className="p-6">Loading...</div>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Study Report</h1>

      <h2 className="text-xl font-semibold mt-4">Study Sessions</h2>
      <ul className="list-disc list-inside">
        {report.sessions.map((s, index) => (
          <li key={index}>
            {s.date}: {s.duration} minutes - {s.notes || 'No notes'}
          </li>
        ))}
      </ul>

      <h2 className="text-xl font-semibold mt-6">Challenge Progress</h2>
      {report.active_challenges.map((ch, index) => (
        <div key={index} className="mt-2">
          <h3 className="font-semibold">{ch.name}</h3>
          <p>{ch.completed_days}/{ch.total_days} days ({ch.percent_complete}%)</p>
          <p>Status Today: {ch.today_status}</p>
        </div>
      ))}
    </div>
  );
};

export default ProgressStudyReport;
