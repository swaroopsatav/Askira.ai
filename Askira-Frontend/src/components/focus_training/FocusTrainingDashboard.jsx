import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { focusTrainingAPI } from '../../utils/api';
import { useAuth } from '../../contexts/AuthContext';

const FocusTrainingDashboard = () => {
  const { accessToken } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState(null);
  const [latestAssessment, setLatestAssessment] = useState(null);
  const [activePlans, setActivePlans] = useState([]);
  const [recommendedExercises, setRecommendedExercises] = useState([]);

  useEffect(() => {
    const fetchDashboardData = async () => {
      if (!accessToken) return;
      
      setLoading(true);
      try {
        // Fetch session stats
        const statsResponse = await focusTrainingAPI.getSessionStats();
        setStats(statsResponse.data);
        
        // Fetch latest assessment
        try {
          const assessmentResponse = await focusTrainingAPI.getLatestAssessment();
          setLatestAssessment(assessmentResponse.data);
        } catch (err) {
          // It's okay if there's no assessment yet
          if (err.response && err.response.status !== 404) {
            console.error('Error fetching assessment:', err);
          }
        }
        
        // Fetch active plans
        const plansResponse = await focusTrainingAPI.getActivePlans();
        setActivePlans(plansResponse.data);
        
        // Fetch recommended exercises
        const exercisesResponse = await focusTrainingAPI.getRecommendedExercises();
        setRecommendedExercises(exercisesResponse.data.slice(0, 3)); // Just get top 3
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
        setError('Failed to load focus training data. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, [accessToken]);

  const formatDate = (dateString) => {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
        <strong className="font-bold">Error!</strong>
        <span className="block sm:inline"> {error}</span>
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-6">Focus Training Dashboard</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {/* Stats Cards */}
        <div className="bg-blue-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-blue-700 mb-2">Total Sessions</h3>
          <p className="text-3xl font-bold">{stats?.total_sessions || 0}</p>
        </div>
        
        <div className="bg-green-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-green-700 mb-2">Total Minutes</h3>
          <p className="text-3xl font-bold">{stats?.total_minutes || 0}</p>
        </div>
        
        <div className="bg-purple-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-purple-700 mb-2">Avg. Duration</h3>
          <p className="text-3xl font-bold">{stats?.average_duration ? Math.round(stats.average_duration) : 0} min</p>
        </div>
        
        <div className="bg-yellow-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold text-yellow-700 mb-2">Active Plans</h3>
          <p className="text-3xl font-bold">{activePlans.length}</p>
        </div>
      </div>
      
      {/* Quick Actions */}
      <div className="flex flex-wrap gap-3 mb-8">
        <button
          onClick={() => navigate('/focus-training/assessment')}
          className="bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded transition-colors"
        >
          {latestAssessment ? 'Retake Assessment' : 'Take Assessment'}
        </button>
        
        <button
          onClick={() => navigate('/focus-training/exercises')}
          className="bg-green-500 hover:bg-green-600 text-white font-medium py-2 px-4 rounded transition-colors"
        >
          Browse Exercises
        </button>
        
        <button
          onClick={() => navigate('/focus-training/plans')}
          className="bg-purple-500 hover:bg-purple-600 text-white font-medium py-2 px-4 rounded transition-colors"
        >
          View Training Plans
        </button>
      </div>
      
      {/* Assessment Summary */}
      <div className="mb-8">
        <h3 className="text-xl font-semibold mb-4">Focus Assessment</h3>
        {latestAssessment ? (
          <div className="bg-gray-50 p-4 rounded-lg">
            <div className="flex justify-between mb-2">
              <span className="font-medium">Last Assessment:</span>
              <span>{formatDate(latestAssessment.date_taken)}</span>
            </div>
            
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <span className="text-gray-600 text-sm">Distractibility:</span>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    className="bg-blue-600 h-2.5 rounded-full" 
                    style={{ width: `${(latestAssessment.distractibility_score / 10) * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div>
                <span className="text-gray-600 text-sm">Attention Span:</span>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    className="bg-green-600 h-2.5 rounded-full" 
                    style={{ width: `${(latestAssessment.attention_span_score / 10) * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div>
                <span className="text-gray-600 text-sm">Multitasking:</span>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    className="bg-yellow-600 h-2.5 rounded-full" 
                    style={{ width: `${(latestAssessment.multitasking_score / 10) * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div>
                <span className="text-gray-600 text-sm">Focus Recovery:</span>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    className="bg-purple-600 h-2.5 rounded-full" 
                    style={{ width: `${(latestAssessment.focus_recovery_score / 10) * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>
            
            <Link 
              to="/focus-training/assessment" 
              className="text-blue-500 hover:text-blue-700 font-medium text-sm"
            >
              Retake Assessment →
            </Link>
          </div>
        ) : (
          <div className="bg-gray-50 p-4 rounded-lg text-center">
            <p className="text-gray-600 mb-4">
              You haven't taken a focus assessment yet. Take an assessment to get personalized recommendations.
            </p>
            <Link 
              to="/focus-training/assessment" 
              className="bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded transition-colors"
            >
              Take Assessment
            </Link>
          </div>
        )}
      </div>
      
      {/* Active Plans */}
      <div className="mb-8">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-semibold">Active Training Plans</h3>
          <Link 
            to="/focus-training/plans" 
            className="text-blue-500 hover:text-blue-700 font-medium text-sm"
          >
            View All Plans →
          </Link>
        </div>
        
        {activePlans.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {activePlans.slice(0, 2).map(plan => (
              <div key={plan.id} className="bg-white border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold mb-2">{plan.title}</h4>
                <p className="text-gray-600 text-sm mb-3 line-clamp-2">{plan.description}</p>
                <div className="flex justify-between text-xs text-gray-500 mb-3">
                  <span>{formatDate(plan.start_date)}</span>
                  <span>to</span>
                  <span>{formatDate(plan.end_date)}</span>
                </div>
                <Link 
                  to={`/focus-training/plans/${plan.id}`}
                  className="text-blue-500 hover:text-blue-700 font-medium text-sm"
                >
                  View Plan →
                </Link>
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-gray-50 p-4 rounded-lg text-center">
            <p className="text-gray-600 mb-4">
              You don't have any active training plans. Generate a personalized plan based on your assessment.
            </p>
            <Link 
              to="/focus-training/plans" 
              className="bg-purple-500 hover:bg-purple-600 text-white font-medium py-2 px-4 rounded transition-colors"
            >
              Create Training Plan
            </Link>
          </div>
        )}
      </div>
      
      {/* Recommended Exercises */}
      <div>
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-semibold">Recommended Exercises</h3>
          <Link 
            to="/focus-training/exercises" 
            className="text-blue-500 hover:text-blue-700 font-medium text-sm"
          >
            View All Exercises →
          </Link>
        </div>
        
        {recommendedExercises.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {recommendedExercises.map(exercise => (
              <div key={exercise.id} className="bg-white border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold mb-2">{exercise.title}</h4>
                <div className="flex gap-2 mb-2">
                  <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-0.5 rounded">
                    {exercise.get_exercise_type_display || exercise.exercise_type}
                  </span>
                  <span className="bg-green-100 text-green-800 text-xs font-medium px-2 py-0.5 rounded">
                    {exercise.duration_minutes} min
                  </span>
                </div>
                <p className="text-gray-600 text-sm mb-3 line-clamp-2">{exercise.description}</p>
                <button
                  onClick={() => navigate(`/focus-training/exercises/${exercise.id}`)}
                  className="text-blue-500 hover:text-blue-700 font-medium text-sm"
                >
                  Start Exercise →
                </button>
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-gray-50 p-4 rounded-lg text-center">
            <p className="text-gray-600 mb-4">
              {latestAssessment 
                ? "We don't have any specific recommendations for you yet. Browse all exercises to find something that interests you."
                : "Complete a focus assessment to get personalized exercise recommendations."}
            </p>
            <Link 
              to={latestAssessment ? "/focus-training/exercises" : "/focus-training/assessment"}
              className="bg-green-500 hover:bg-green-600 text-white font-medium py-2 px-4 rounded transition-colors"
            >
              {latestAssessment ? "Browse Exercises" : "Take Assessment"}
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};

export default FocusTrainingDashboard;