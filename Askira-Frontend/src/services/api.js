// src/services/api.js
import { api } from '../utils/api';

// Progress tracking APIs
export const getActiveChallenges = async () => {
  try {
    const response = await api.get('progress/active-challenges/');
    if (response.data && response.data.status === 'success') {
      return response.data.data || [];
    }
    console.warn('Unexpected response format from getActiveChallenges:', response.data);
    return [];
  } catch (error) {
    console.error('Error fetching active challenges:', error);
    // Return mock data in development if API is not available
    if (process.env.NODE_ENV === 'development') {
      console.warn('Using mock data for active challenges');
      return [
        {
          id: 1,
          name: '7-Day Study Streak',
          description: 'Study for at least 30 minutes every day for 7 days',
          target_days: 7,
          start_date: new Date().toISOString(),
          end_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
          is_joined: true,
          progress_percentage: 42,
          current_streak: 3
        }
      ];
    }
    return [];
  }
};

export const getAvailableChallenges = async () => {
  try {
    const response = await api.get('progress/active-challenges/');
    const userChallenges = await getActiveChallenges();
    const userChallengeIds = new Set(userChallenges.map(uc => uc.id));
    if (response.data && response.data.status === 'success') {
      return (response.data.data || []).filter(challenge => !userChallengeIds.has(challenge.id));
    }
    return [];
  } catch (error) {
    console.error('Error fetching available challenges:', error);
    return [];
  }
};

export const joinChallenge = async (challengeId) => {
  try {
    const response = await api.post(`progress/challenges/${challengeId}/join/`);
    return response.data;
  } catch (error) {
    console.error('Error joining challenge:', error);
    throw error;
  }
};

export const getChallengeDetail = async (id) => {
  try {
    // Get all challenges and find the one with matching ID
    const response = await api.get('progress/active-challenges/');
    if (response.data && response.data.status === 'success') {
      return response.data.data.find(challenge => challenge.id === id) || null;
    }
    return null;
  } catch (error) {
    console.error('Error fetching challenge details:', error);
    return null;
  }
};

export const markChallengeProgress = async (userChallengeId) => {
  try {
    const response = await api.post(`progress/challenges/${userChallengeId}/progress/`);
    return response.data;
  } catch (error) {
    console.error('Error marking progress:', error);
    throw error;
  }
};

export const getStudyReport = async () => {
  try {
    const response = await api.get('progress/study-report/');
    if (response.data && response.data.status === 'success') {
      // Consistent field: use active_challenges_data as returned by backend
      return response.data.data || {};
    }
    console.warn('Unexpected response format from getStudyReport:', response.data);
    // Return mock data in development if API is not available
    if (process.env.NODE_ENV === 'development') {
      console.warn('Using mock data for study report');
      return {
        total_study_time_minutes: 1250,
        total_sessions: 42,
        completed_challenges: 3,
        active_challenges: 2,
        daily_average_minutes: 45,
        recent_activity: [
          { id: 1, duration_minutes: 60, notes: 'Studied React hooks', date: '2023-05-15' },
          { id: 2, duration_minutes: 45, notes: 'Practiced algorithms', date: '2023-05-14' },
          { id: 3, duration_minutes: 30, notes: 'Read documentation', date: '2023-05-13' }
        ],
        active_challenges_data: [
          {
            id: 1,
            challenge: {
              id: 1,
              name: '7-Day Study Streak',
              description: 'Study for at least 30 minutes every day for 7 days',
              target_days: 7
            },
            progress_percentage: 42,
            current_streak: 3
          }
        ]
      };
    }
    return {};
  } catch (error) {
    console.error('Error fetching study report:', error);
    return {};
  }
};

export default api;