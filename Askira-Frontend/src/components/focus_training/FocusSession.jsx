import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { focusTrainingAPI } from '../../utils/api';
import { useAuth } from '../../contexts/AuthContext';

const FocusSession = () => {
  const { sessionId } = useParams();
  const { accessToken } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [session, setSession] = useState(null);
  const [exercise, setExercise] = useState(null);
  const [timer, setTimer] = useState(0);
  const [isActive, setIsActive] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [showInstructions, setShowInstructions] = useState(true);
  const [showFeedback, setShowFeedback] = useState(false);
  const [feedback, setFeedback] = useState({
    effectiveness_rating: 5,
    difficulty_rating: 5,
    notes: ''
  });
  
  const intervalRef = useRef(null);

  useEffect(() => {
    const fetchSession = async () => {
      if (!accessToken || !sessionId) return;
      
      setLoading(true);
      try {
        const response = await focusTrainingAPI.getSession(sessionId);
        setSession(response.data);
        
        // Fetch the exercise details
        const exerciseResponse = await focusTrainingAPI.getExercise(response.data.exercise);
        setExercise(exerciseResponse.data);
        
        // Set the timer based on exercise duration (convert minutes to seconds)
        setTimer(exerciseResponse.data.duration_minutes * 60);
      } catch (err) {
        console.error('Error fetching session:', err);
        setError('Failed to load session. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchSession();
    
    // Cleanup interval on unmount
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [accessToken, sessionId]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const startTimer = () => {
    setIsActive(true);
    setIsPaused(false);
    setShowInstructions(false);
    
    intervalRef.current = setInterval(() => {
      setTimer((prevTimer) => {
        if (prevTimer <= 1) {
          clearInterval(intervalRef.current);
          setShowFeedback(true);
          return 0;
        }
        return prevTimer - 1;
      });
    }, 1000);
  };

  const pauseTimer = () => {
    clearInterval(intervalRef.current);
    setIsPaused(true);
  };

  const resumeTimer = () => {
    setIsPaused(false);
    
    intervalRef.current = setInterval(() => {
      setTimer((prevTimer) => {
        if (prevTimer <= 1) {
          clearInterval(intervalRef.current);
          setShowFeedback(true);
          return 0;
        }
        return prevTimer - 1;
      });
    }, 1000);
  };

  const resetTimer = () => {
    clearInterval(intervalRef.current);
    setIsActive(false);
    setIsPaused(false);
    setTimer(exercise.duration_minutes * 60);
    setShowInstructions(true);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFeedback({
      ...feedback,
      [name]: value
    });
  };

  const handleSliderChange = (e) => {
    const { name, value } = e.target;
    setFeedback({
      ...feedback,
      [name]: parseInt(value, 10)
    });
  };

  const handleComplete = async () => {
    try {
      await focusTrainingAPI.completeSession(sessionId, feedback);
      navigate('/focus-training/exercises', { state: { sessionCompleted: true } });
    } catch (err) {
      console.error('Error completing session:', err);
      setError('Failed to save your feedback. Please try again.');
    }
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

  if (!session || !exercise) {
    return (
      <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded relative" role="alert">
        <strong className="font-bold">Session not found!</strong>
        <span className="block sm:inline"> The requested focus session could not be found.</span>
      </div>
    );
  }

  if (showFeedback) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h2 className="text-2xl font-bold mb-4">Session Complete!</h2>
        <p className="mb-6">
          Great job completing your focus session. Please provide some feedback to help track your progress.
        </p>
        
        <form onSubmit={(e) => { e.preventDefault(); handleComplete(); }}>
          <div className="space-y-6">
            {/* Effectiveness Rating */}
            <div>
              <label className="block text-gray-700 font-medium mb-2">
                How effective was this exercise? (1-10)
              </label>
              <div className="flex items-center">
                <span className="mr-2 text-sm">1</span>
                <input
                  type="range"
                  name="effectiveness_rating"
                  min="1"
                  max="10"
                  value={feedback.effectiveness_rating}
                  onChange={handleSliderChange}
                  className="w-full"
                />
                <span className="ml-2 text-sm">10</span>
              </div>
              <div className="text-center text-sm mt-1">
                {feedback.effectiveness_rating}
              </div>
            </div>
            
            {/* Difficulty Rating */}
            <div>
              <label className="block text-gray-700 font-medium mb-2">
                How difficult was this exercise? (1-10)
              </label>
              <div className="flex items-center">
                <span className="mr-2 text-sm">1</span>
                <input
                  type="range"
                  name="difficulty_rating"
                  min="1"
                  max="10"
                  value={feedback.difficulty_rating}
                  onChange={handleSliderChange}
                  className="w-full"
                />
                <span className="ml-2 text-sm">10</span>
              </div>
              <div className="text-center text-sm mt-1">
                {feedback.difficulty_rating}
              </div>
            </div>
            
            {/* Notes */}
            <div>
              <label className="block text-gray-700 font-medium mb-2">
                Additional notes (optional)
              </label>
              <textarea
                name="notes"
                value={feedback.notes}
                onChange={handleInputChange}
                className="w-full p-2 border border-gray-300 rounded h-24"
                placeholder="How did you feel during the exercise? Any challenges or insights?"
              ></textarea>
            </div>
            
            <button
              type="submit"
              className="w-full py-2 px-4 bg-blue-500 hover:bg-blue-600 text-white font-medium rounded transition-colors"
            >
              Submit Feedback
            </button>
          </div>
        </form>
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-2">{exercise.title}</h2>
      <div className="flex flex-wrap gap-2 mb-4">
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
      
      {showInstructions ? (
        <div className="mb-6">
          <h3 className="text-xl font-semibold mb-2">Instructions</h3>
          <p className="mb-4">{exercise.description}</p>
          <div className="bg-gray-50 p-4 rounded-lg mb-4">
            <p className="whitespace-pre-line">{exercise.instructions}</p>
          </div>
          
          {exercise.tips && (
            <div className="mt-4">
              <h4 className="font-medium mb-2">Tips:</h4>
              <p className="text-gray-700 whitespace-pre-line">{exercise.tips}</p>
            </div>
          )}
          
          <button
            onClick={startTimer}
            className="mt-6 w-full py-3 px-4 bg-blue-500 hover:bg-blue-600 text-white font-medium rounded-lg transition-colors"
          >
            Start Exercise
          </button>
        </div>
      ) : (
        <div className="text-center">
          <div className="mb-8">
            <div className="text-6xl font-bold mb-4">{formatTime(timer)}</div>
            <div className="text-gray-500">Remaining Time</div>
          </div>
          
          <div className="flex justify-center space-x-4">
            {isPaused ? (
              <button
                onClick={resumeTimer}
                className="py-2 px-6 bg-blue-500 hover:bg-blue-600 text-white font-medium rounded transition-colors"
              >
                Resume
              </button>
            ) : (
              <button
                onClick={pauseTimer}
                className="py-2 px-6 bg-yellow-500 hover:bg-yellow-600 text-white font-medium rounded transition-colors"
              >
                Pause
              </button>
            )}
            
            <button
              onClick={resetTimer}
              className="py-2 px-6 bg-gray-500 hover:bg-gray-600 text-white font-medium rounded transition-colors"
            >
              Reset
            </button>
            
            <button
              onClick={() => setShowFeedback(true)}
              className="py-2 px-6 bg-green-500 hover:bg-green-600 text-white font-medium rounded transition-colors"
            >
              Complete
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default FocusSession;