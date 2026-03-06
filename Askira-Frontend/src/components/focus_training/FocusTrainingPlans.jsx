import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { focusTrainingAPI } from '../../utils/api';
import { useAuth } from '../../contexts/AuthContext';

const FocusTrainingPlans = () => {
  const { accessToken } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [plans, setPlans] = useState([]);
  const [activePlans, setActivePlans] = useState([]);
  const [selectedPlan, setSelectedPlan] = useState(null);
  const [showPlanDetails, setShowPlanDetails] = useState(false);
  const [generatingPlan, setGeneratingPlan] = useState(false);
  const [planGenerated, setPlanGenerated] = useState(false);
  const [newPlanId, setNewPlanId] = useState(null);

  useEffect(() => {
    const fetchPlans = async () => {
      if (!accessToken) return;
      
      setLoading(true);
      try {
        // Fetch all plans
        const plansResponse = await focusTrainingAPI.getPlans();
        setPlans(plansResponse.data);
        
        // Fetch active plans
        const activePlansResponse = await focusTrainingAPI.getActivePlans();
        setActivePlans(activePlansResponse.data);
      } catch (err) {
        console.error('Error fetching plans:', err);
        setError('Failed to load training plans. Please try again later.');
      } finally {
        setLoading(false);
      }
    };

    fetchPlans();
  }, [accessToken]);

  const handleGeneratePlan = async () => {
    setGeneratingPlan(true);
    setError(null);
    
    try {
      const response = await focusTrainingAPI.generatePlan();
      setPlanGenerated(true);
      setNewPlanId(response.data.id);
      
      // Refresh plans list
      const plansResponse = await focusTrainingAPI.getPlans();
      setPlans(plansResponse.data);
      
      const activePlansResponse = await focusTrainingAPI.getActivePlans();
      setActivePlans(activePlansResponse.data);
    } catch (err) {
      console.error('Error generating plan:', err);
      if (err.response && err.response.status === 400) {
        setError('Please complete a focus assessment first to generate a personalized plan.');
      } else {
        setError('Failed to generate training plan. Please try again later.');
      }
    } finally {
      setGeneratingPlan(false);
    }
  };

  const handleViewPlan = async (planId) => {
    try {
      const response = await focusTrainingAPI.getPlan(planId);
      setSelectedPlan(response.data);
      setShowPlanDetails(true);
    } catch (err) {
      console.error('Error fetching plan details:', err);
      setError('Failed to load plan details. Please try again.');
    }
  };

  const handleUpdatePlanStatus = async (planId, newStatus) => {
    try {
      await focusTrainingAPI.updatePlanStatus(planId, newStatus);
      
      // Refresh plans
      const plansResponse = await focusTrainingAPI.getPlans();
      setPlans(plansResponse.data);
      
      const activePlansResponse = await focusTrainingAPI.getActivePlans();
      setActivePlans(activePlansResponse.data);
      
      // Update selected plan if it's the one being modified
      if (selectedPlan && selectedPlan.id === planId) {
        const updatedPlanResponse = await focusTrainingAPI.getPlan(planId);
        setSelectedPlan(updatedPlanResponse.data);
      }
    } catch (err) {
      console.error('Error updating plan status:', err);
      setError('Failed to update plan status. Please try again.');
    }
  };

  const formatDate = (dateString) => {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
  };

  const getPlanStatusBadge = (status) => {
    switch (status) {
      case 'not_started':
        return <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2.5 py-0.5 rounded">Not Started</span>;
      case 'in_progress':
        return <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2.5 py-0.5 rounded">In Progress</span>;
      case 'completed':
        return <span className="bg-green-100 text-green-800 text-xs font-medium px-2.5 py-0.5 rounded">Completed</span>;
      case 'abandoned':
        return <span className="bg-red-100 text-red-800 text-xs font-medium px-2.5 py-0.5 rounded">Abandoned</span>;
      default:
        return <span className="bg-gray-100 text-gray-800 text-xs font-medium px-2.5 py-0.5 rounded">{status}</span>;
    }
  };

  const renderPlanCard = (plan) => (
    <div key={plan.id} className="bg-white rounded-lg shadow-md p-4 mb-4">
      <div className="flex justify-between items-start mb-2">
        <h3 className="text-xl font-semibold">{plan.title}</h3>
        {getPlanStatusBadge(plan.status)}
      </div>
      <p className="text-gray-600 mb-3">{plan.description}</p>
      <div className="flex justify-between text-sm text-gray-500 mb-4">
        <span>Start: {formatDate(plan.start_date)}</span>
        <span>End: {formatDate(plan.end_date)}</span>
      </div>
      <button
        onClick={() => handleViewPlan(plan.id)}
        className="w-full bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded transition-colors"
      >
        View Plan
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

  if (showPlanDetails && selectedPlan) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold">{selectedPlan.title}</h2>
          <button
            onClick={() => setShowPlanDetails(false)}
            className="text-gray-500 hover:text-gray-700"
          >
            ← Back to Plans
          </button>
        </div>
        
        <div className="mb-6">
          <p className="text-gray-600 mb-4">{selectedPlan.description}</p>
          <div className="flex flex-wrap gap-4 mb-4">
            {getPlanStatusBadge(selectedPlan.status)}
            <span className="bg-purple-100 text-purple-800 text-xs font-medium px-2.5 py-0.5 rounded">
              {formatDate(selectedPlan.start_date)} - {formatDate(selectedPlan.end_date)}
            </span>
          </div>
          
          {/* Status update buttons */}
          <div className="flex flex-wrap gap-2 mb-6">
            {selectedPlan.status === 'not_started' && (
              <button
                onClick={() => handleUpdatePlanStatus(selectedPlan.id, 'in_progress')}
                className="bg-blue-500 hover:bg-blue-600 text-white text-sm font-medium py-1 px-3 rounded transition-colors"
              >
                Start Plan
              </button>
            )}
            {selectedPlan.status === 'in_progress' && (
              <button
                onClick={() => handleUpdatePlanStatus(selectedPlan.id, 'completed')}
                className="bg-green-500 hover:bg-green-600 text-white text-sm font-medium py-1 px-3 rounded transition-colors"
              >
                Mark as Completed
              </button>
            )}
            {(selectedPlan.status === 'not_started' || selectedPlan.status === 'in_progress') && (
              <button
                onClick={() => handleUpdatePlanStatus(selectedPlan.id, 'abandoned')}
                className="bg-red-500 hover:bg-red-600 text-white text-sm font-medium py-1 px-3 rounded transition-colors"
              >
                Abandon Plan
              </button>
            )}
          </div>
        </div>
        
        <h3 className="text-xl font-semibold mb-4">Exercises</h3>
        
        {selectedPlan.plan_exercises && selectedPlan.plan_exercises.length > 0 ? (
          <div>
            {/* Group exercises by day */}
            {Array.from(new Set(selectedPlan.plan_exercises.map(pe => pe.day_number))).sort((a, b) => a - b).map(day => (
              <div key={day} className="mb-6">
                <h4 className="text-lg font-medium mb-3">Day {day}</h4>
                <div className="space-y-4">
                  {selectedPlan.plan_exercises
                    .filter(pe => pe.day_number === day)
                    .sort((a, b) => a.order - b.order)
                    .map(pe => (
                      <div key={pe.id} className="bg-gray-50 p-4 rounded-lg">
                        <div className="flex justify-between items-start mb-2">
                          <h5 className="font-semibold">{pe.exercise.title}</h5>
                          <span className="bg-blue-100 text-blue-800 text-xs font-medium px-2 py-0.5 rounded">
                            {pe.exercise.get_exercise_type_display || pe.exercise.exercise_type}
                          </span>
                        </div>
                        <p className="text-gray-600 text-sm mb-2">{pe.exercise.description}</p>
                        <div className="flex gap-2 text-xs text-gray-500 mb-3">
                          <span>{pe.exercise.get_difficulty_level_display || `Level ${pe.exercise.difficulty_level}`}</span>
                          <span>•</span>
                          <span>{pe.exercise.duration_minutes} minutes</span>
                        </div>
                        
                        {pe.custom_instructions && (
                          <div className="mt-2 text-sm">
                            <span className="font-medium">Custom instructions:</span>
                            <p className="text-gray-700">{pe.custom_instructions}</p>
                          </div>
                        )}
                        
                        <button
                          onClick={() => navigate(`/focus-training/exercises/${pe.exercise.id}`)}
                          className="mt-2 text-blue-500 hover:text-blue-700 text-sm font-medium"
                        >
                          View Exercise
                        </button>
                      </div>
                    ))}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500">No exercises found in this plan.</p>
        )}
      </div>
    );
  }

  if (planGenerated) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-green-100 text-green-500 mb-4">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h2 className="text-2xl font-bold mb-2">Plan Generated Successfully!</h2>
          <p className="text-gray-600">
            Your personalized focus training plan has been created based on your assessment results.
          </p>
        </div>
        
        <div className="flex justify-center gap-4">
          <button
            onClick={() => handleViewPlan(newPlanId)}
            className="bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-6 rounded transition-colors"
          >
            View Plan
          </button>
          <button
            onClick={() => setPlanGenerated(false)}
            className="bg-gray-200 hover:bg-gray-300 text-gray-800 font-medium py-2 px-6 rounded transition-colors"
          >
            Back to Plans
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">Focus Training Plans</h2>
        <button
          onClick={handleGeneratePlan}
          disabled={generatingPlan}
          className={`py-2 px-4 rounded font-medium ${
            generatingPlan
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-green-500 hover:bg-green-600 text-white'
          }`}
        >
          {generatingPlan ? 'Generating...' : 'Generate New Plan'}
        </button>
      </div>
      
      {error && (
        <div className="mb-6 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative" role="alert">
          <strong className="font-bold">Error!</strong>
          <span className="block sm:inline"> {error}</span>
          {error.includes('assessment') && (
            <div className="mt-2">
              <button
                onClick={() => navigate('/focus-training/assessment')}
                className="text-red-700 font-medium underline"
              >
                Take Assessment Now
              </button>
            </div>
          )}
        </div>
      )}
      
      {activePlans.length > 0 && (
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4">Active Plans</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {activePlans.map(renderPlanCard)}
          </div>
        </div>
      )}
      
      <h3 className="text-xl font-semibold mb-4">All Plans</h3>
      {plans.length === 0 ? (
        <p className="text-gray-500">
          You don't have any training plans yet. Generate a personalized plan based on your focus assessment.
        </p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {plans.map(renderPlanCard)}
        </div>
      )}
    </div>
  );
};

export default FocusTrainingPlans;