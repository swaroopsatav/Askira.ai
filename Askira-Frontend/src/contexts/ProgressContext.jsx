// src/contexts/ProgressContext.jsx
import React, { createContext, useContext, useState, useEffect } from 'react';
import { 
  getActiveChallenges, 
  getStudyReport, 
  markChallengeProgress, 
  joinChallenge 
} from '../services/api';

const ProgressContext = createContext();

export const useProgress = () => useContext(ProgressContext);

export const ProgressProvider = ({ children }) => {
  const [activeChallenges, setActiveChallenges] = useState([]);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadChallenges = async () => {
    setLoading(true);
    const challenges = await getActiveChallenges();
    setActiveChallenges(challenges);
    setLoading(false);
  };

  const loadStudyReport = async () => {
    setLoading(true);
    const reportData = await getStudyReport();
    setReport(reportData);
    setLoading(false);
  };

  const completeToday = async (challengeId) => {
    await markProgress(challengeId);
    await loadChallenges();
    await loadStudyReport();
  };

  const join = async (challengeId) => {
    await joinNewChallenge(challengeId);
    await loadChallenges();
  };

  const markProgress = async (challengeId) => {
    try {
      await markChallengeProgress(challengeId);
      await loadChallenges();
    } catch (error) {
      console.error('Error marking progress:', error);
      throw error;
    }
  };

  const joinNewChallenge = async (challengeId) => {
    try {
      await joinChallenge(challengeId);
      await loadChallenges();
    } catch (error) {
      console.error('Error joining challenge:', error);
      throw error;
    }
  };

  useEffect(() => {
    loadChallenges();
    loadStudyReport();
  }, []);

  return (
    <ProgressContext.Provider
      value={{
        activeChallenges,
        report,
        loading,
        refreshChallenges: loadChallenges,
        refreshReport: loadStudyReport,
        completeToday,
        join,
      }}
    >
      {children}
    </ProgressContext.Provider>
  );
};
