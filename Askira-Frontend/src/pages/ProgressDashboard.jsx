// src/pages/ProgressDashboard.jsx
import React, { useEffect, useState } from 'react';
import { getActiveChallenges, getStudyReport } from '../services/api';
import { Link } from 'react-router-dom';
import ChallengeCard from '../components/ChallengeCard';
import ProgressBar from '../components/ProgressBar';
import SessionItem from '../components/SessionItem';
import Layout from '../components/Layout';

const ProgressDashboard = () => {
  const [challenges, setChallenges] = useState([]);
  const [studyReport, setStudyReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        console.log('Starting to fetch progress data...');
        setLoading(true);
        
        // Fetch challenges and study report in parallel
        console.log('Making API calls...');
        const [challengesData, reportData] = await Promise.all([
          getActiveChallenges().catch(e => {
            console.error('Error in getActiveChallenges:', e);
            return [];
          }),
          getStudyReport().catch(e => {
            console.error('Error in getStudyReport:', e);
            return {};
          })
        ]);
        
        console.log('API responses:', { challengesData, reportData });
        
        setChallenges(Array.isArray(challengesData) ? challengesData : []);
        setStudyReport(reportData || {});
      } catch (err) {
        console.error('Failed to load data:', err);
        setError('Failed to load progress data. Please try again later.');
      } finally {
        console.log('Finished loading data');
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);

  console.log('Render state:', { loading, error, challenges, studyReport });

  if (loading) {
    return (
      <Layout>
        <div className="p-6">
          <h1 className="text-2xl font-bold mb-4">Progress Dashboard</h1>
          <div className="animate-pulse space-y-4">
            <div className="h-6 bg-gray-200 rounded w-1/2"></div>
            <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          </div>
        </div>
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout>
        <div className="p-6">
          <h1 className="text-2xl font-bold mb-4">Progress Dashboard</h1>
          <div className="text-red-600 mb-4">{error}</div>
          <button 
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Retry
          </button>
        </div>
      </Layout>
    );
  }

  // If we have no data and no error, show a message
  if (!loading && !error && (!challenges || challenges.length === 0) && !studyReport) {
    return (
      <Layout>
        <div className="p-6">
          <h1 className="text-2xl font-bold mb-4">Progress Dashboard</h1>
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4">
            <div className="flex">
              <div className="flex-shrink-0">
                <svg className="h-5 w-5 text-yellow-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
              </div>
              <div className="ml-3">
                <p className="text-sm text-yellow-700">
                  No progress data available. Start a challenge to see your progress here.
                </p>
                <div className="mt-4">
                  <Link 
                    to="/progress/challenges" 
                    className="bg-yellow-50 text-sm font-medium text-yellow-700 hover:text-yellow-600"
                  >
                    Browse Challenges <span aria-hidden="true">&rarr;</span>
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="p-6">
        <h1 className="text-2xl font-bold mb-6">Progress Dashboard</h1>
        <div className="mb-8">
          <h1 className="text-2xl font-bold mb-6">Your Progress Overview</h1>
          
          {studyReport && studyReport.overallProgress !== undefined && (
            <div className="bg-white p-6 rounded-lg shadow mb-6">
              <h2 className="text-xl font-semibold mb-4">Overall Progress</h2>
              <ProgressBar 
                progress={studyReport.overallProgress || 0} 
                label={`${studyReport.overallProgress || 0}% Complete`}
              />
            </div>
          )}
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            {studyReport?.recentSessions?.length > 0 && (
              <div className="bg-white p-6 rounded-lg shadow">
                <h2 className="text-xl font-semibold mb-4">Recent Study Sessions</h2>
                <div className="space-y-4">
                  {studyReport.recentSessions.map((session, index) => (
                    <SessionItem key={index} session={session} />
                  ))}
                </div>
              </div>
            )}
            
            {studyReport?.upcomingChallenges?.length > 0 && (
              <div className="bg-white p-6 rounded-lg shadow">
                <h2 className="text-xl font-semibold mb-4">Upcoming Challenges</h2>
                <div className="space-y-4">
                  {studyReport.upcomingChallenges.map((challenge, index) => (
                    <div key={index} className="p-3 border rounded hover:bg-gray-50">
                      <h3 className="font-medium">{challenge.name}</h3>
                      <p className="text-sm text-gray-600">Starts: {challenge.startDate}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
        
        <div>
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-semibold">Active Challenges</h2>
            <Link 
              to="/progress/challenges" 
              className="text-blue-600 hover:text-blue-800 text-sm font-medium"
            >
              View All Challenges →
            </Link>
          </div>
          
          {challenges.length === 0 ? (
            <div className="bg-gray-50 p-6 rounded-lg text-center">
              <p className="text-gray-600 mb-4">You don't have any active challenges yet.</p>
              <Link 
                to="/progress/challenges" 
                className="inline-block px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
              >
                Browse Challenges
              </Link>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {challenges.slice(0, 3).map((challenge) => (
                <ChallengeCard key={challenge.id} challenge={challenge} />
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
};

export default ProgressDashboard;
