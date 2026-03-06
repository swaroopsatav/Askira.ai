import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { focusTrainingAPI } from '../../utils/api';
import { useAuth } from '../../contexts/AuthContext';

const FocusExercises = () => {
  const { accessToken } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [exercises, setExercises] = useState([]);
  const [recommendedExercises, setRecommendedExercises] = useState([]);
  const [activeTab, setActiveTab] = useState('recommended');
  const [exercisesByType, setExercisesByType] = useState({});
  const [exercisesByDifficulty, setExercisesByDifficulty] = useState({});

  useEffect(() => {
    const fetchExercises = async () => {
      if (!accessToken) return;
      
      setLoading(true);
      try {
        // Fetch recommended exercises
        const recommendedResponse = await focusTrainingAPI.getRecommendedExercises();
        setRecommendedExercises(recommendedResponse.data);
        
        // Fetch all exercises
        const allExercisesResponse = await focusTrainingAPI.getExercises();
        setExercises(allExercisesResponse.data);
        
        // Fetch exercises by type
        const byTypeResponse = await focusTrainingAPI.getExercisesByType();
        setExercisesByType(byTypeResponse.data);
        
        // Fetch exercises by difficulty
        const byDifficultyResponse = await focusTrainingAPI.getExercisesByDifficulty();
        setExercisesByDifficulty(byDifficultyResponse.data);
      } catch (err) {
        console.error('Error fetching exercises:', err);
        setError('Failed to load exercises. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchExercises();
  }, [accessToken]);

  const startSession = async (exerciseId) => {
    try {
      const response = await focusTrainingAPI.createSession({
        exercise_id: exerciseId
      });
      
      // Navigate to the session page with the session ID
      navigate(`/focus-training/sessions/${response.data.id}`);
    } catch (err) {
      console.error('Error starting session:', err);
      setError('Failed to start session. Please try again.');
    }
  };

  const renderExerciseCard = (exercise) => (
    <div key={exercise.id} className="bg-white rounded-lg shadow-md p-4 mb-4">
      <h3 className="text-xl font-semibold mb-2">{exercise.title}</h3>
      <div className="flex justify-between mb-2">
        <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2.5 py-0.5 rounded">
          {exercise.get_exercise_type_display || exercise.exercise_type}
        </span>
        <span className="bg-green-100 text-green-800 text-xs font-medium px-2.5 py-0.5 rounded">
          {exercise.get_difficulty_level_display || `Level ${exercise.difficulty_level}`}
        </span>
        <span className="bg-purple-100 text-purple-800 text-xs font-medium px-2.5 py-0.5 rounded">
          {exercise.duration_minutes} min
        </span>
      </div>
      <p className="text-gray-600 mb-4">{exercise.description}</p>
      <div className="mb-4">
        <h4 className="font-medium mb-1">Improves:</h4>
        <div className="flex flex-wrap gap-1">
          {exercise.improves_distractibility && (
            <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded">
              Distractibility
            </span>
          )}
          {exercise.improves_attention_span && (
            <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded">
              Attention Span
            </span>
          )}
          {exercise.improves_multitasking && (
            <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded">
              Multitasking
            </span>
          )}
          {exercise.improves_focus_recovery && (
            <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2 py-0.5 rounded">
              Focus Recovery
            </span>
          )}
        </div>
      </div>
      <button
        onClick={() => startSession(exercise.id)}
        className="w-full bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded transition-colors"
      >
        Start Exercise
      </button>
    </div>
  );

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
      <h2 className="text-2xl font-bold mb-6">Focus Exercises</h2>
      
      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <ul className="flex flex-wrap -mb-px">
          <li className="mr-2">
            <button
              className={`inline-block p-4 ${
                activeTab === 'recommended'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
              onClick={() => setActiveTab('recommended')}
            >
              Recommended
            </button>
          </li>
          <li className="mr-2">
            <button
              className={`inline-block p-4 ${
                activeTab === 'all'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
              onClick={() => setActiveTab('all')}
            >
              All Exercises
            </button>
          </li>
          <li className="mr-2">
            <button
              className={`inline-block p-4 ${
                activeTab === 'byType'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
              onClick={() => setActiveTab('byType')}
            >
              By Type
            </button>
          </li>
          <li>
            <button
              className={`inline-block p-4 ${
                activeTab === 'byDifficulty'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
              onClick={() => setActiveTab('byDifficulty')}
            >
              By Difficulty
            </button>
          </li>
        </ul>
      </div>
      
      {/* Tab content */}
      <div className="tab-content">
        {activeTab === 'recommended' && (
          <div>
            <h3 className="text-xl font-semibold mb-4">Recommended for You</h3>
            {recommendedExercises.length === 0 ? (
              <p className="text-gray-600">
                Complete a focus assessment to get personalized recommendations.
                <button
                  onClick={() => navigate('/focus-training/assessment')}
                  className="ml-2 text-blue-500 hover:text-blue-700"
                >
                  Take Assessment
                </button>
              </p>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {recommendedExercises.map(renderExerciseCard)}
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'all' && (
          <div>
            <h3 className="text-xl font-semibold mb-4">All Exercises</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {exercises.map(renderExerciseCard)}
            </div>
          </div>
        )}
        
        {activeTab === 'byType' && (
          <div>
            <h3 className="text-xl font-semibold mb-4">Exercises by Type</h3>
            {Object.entries(exercisesByType).map(([type, typeExercises]) => (
              <div key={type} className="mb-8">
                <h4 className="text-lg font-medium mb-3 capitalize">
                  {type.replace('_', ' ')}
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {typeExercises.map(renderExerciseCard)}
                </div>
              </div>
            ))}
          </div>
        )}
        
        {activeTab === 'byDifficulty' && (
          <div>
            <h3 className="text-xl font-semibold mb-4">Exercises by Difficulty</h3>
            {Object.entries(exercisesByDifficulty).sort((a, b) => a[0] - b[0]).map(([level, levelExercises]) => (
              <div key={level} className="mb-8">
                <h4 className="text-lg font-medium mb-3">
                  {level === '1' ? 'Beginner' : level === '2' ? 'Intermediate' : 'Advanced'}
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {levelExercises.map(renderExerciseCard)}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default FocusExercises;