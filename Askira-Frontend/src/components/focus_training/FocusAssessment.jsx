import React, { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';

const FocusAssessment = ({ onAssessmentComplete }) => {
  const { accessToken } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [latestAssessment, setLatestAssessment] = useState(null);
  const [formData, setFormData] = useState({
    distractibility_score: 5,
    attention_span_score: 5,
    multitasking_score: 5,
    focus_recovery_score: 5,
    noise_sensitivity: 5,
    visual_sensitivity: 5,
    preferred_study_time: 'afternoon',
    notes: ''
  });

  // Fetch the latest assessment if available
  useEffect(() => {
    const fetchLatestAssessment = async () => {
      if (!accessToken) return;
      
      setLoading(true);
      try {
        const response = await axios.get('/api/v1/focus-training/assessments/latest/', {
          headers: {
            Authorization: `Bearer ${accessToken}`
          }
        });
        setLatestAssessment(response.data);
      } catch (err) {
        if (err.response && err.response.status !== 404) {
          setError('Failed to fetch your latest assessment. Please try again.');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchLatestAssessment();
  }, [accessToken]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value
    });
  };

  const handleSliderChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: parseInt(value, 10)
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!accessToken) {
      setError('You must be logged in to submit an assessment.');
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      await axios.post('/api/v1/focus-training/assessments/', formData, {
        headers: {
          Authorization: `Bearer ${accessToken}`
        }
      });
      
      setSuccess(true);
      
      // If a callback was provided, call it
      if (onAssessmentComplete) {
        onAssessmentComplete();
      }
    } catch (err) {
      setError('Failed to submit your assessment. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h2 className="text-2xl font-bold text-green-600 mb-4">Assessment Submitted!</h2>
        <p className="mb-4">
          Thank you for completing your focus assessment. Based on your responses, 
          we'll create a personalized focus training plan for you.
        </p>
        <button
          onClick={() => setSuccess(false)}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 transition-colors"
        >
          Take Another Assessment
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-2xl font-bold mb-4">Focus Assessment</h2>
      
      {latestAssessment && (
        <div className="mb-6 p-4 bg-blue-50 rounded-lg">
          <p className="font-semibold">
            You last took this assessment on {new Date(latestAssessment.date_taken).toLocaleDateString()}.
          </p>
          <p className="text-sm text-gray-600 mt-1">
            Taking it again will help us track your progress and refine your training plan.
          </p>
        </div>
      )}
      
      {error && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded-lg">
          {error}
        </div>
      )}
      
      <form onSubmit={handleSubmit}>
        <div className="space-y-6">
          {/* Distractibility Score */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How easily are you distracted? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = more distractible</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="distractibility_score"
                min="1"
                max="10"
                value={formData.distractibility_score}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.distractibility_score}
            </div>
          </div>
          
          {/* Attention Span Score */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How would you rate your attention span? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = longer attention span</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="attention_span_score"
                min="1"
                max="10"
                value={formData.attention_span_score}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.attention_span_score}
            </div>
          </div>
          
          {/* Multitasking Score */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How well can you multitask? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = better multitasking</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="multitasking_score"
                min="1"
                max="10"
                value={formData.multitasking_score}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.multitasking_score}
            </div>
          </div>
          
          {/* Focus Recovery Score */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How quickly can you regain focus after a distraction? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = faster recovery</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="focus_recovery_score"
                min="1"
                max="10"
                value={formData.focus_recovery_score}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.focus_recovery_score}
            </div>
          </div>
          
          {/* Noise Sensitivity */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How sensitive are you to noise while studying? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = more sensitive</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="noise_sensitivity"
                min="1"
                max="10"
                value={formData.noise_sensitivity}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.noise_sensitivity}
            </div>
          </div>
          
          {/* Visual Sensitivity */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              How sensitive are you to visual distractions? (1-10)
              <span className="text-sm text-gray-500 ml-2">Higher = more sensitive</span>
            </label>
            <div className="flex items-center">
              <span className="mr-2 text-sm">1</span>
              <input
                type="range"
                name="visual_sensitivity"
                min="1"
                max="10"
                value={formData.visual_sensitivity}
                onChange={handleSliderChange}
                className="w-full"
              />
              <span className="ml-2 text-sm">10</span>
            </div>
            <div className="text-center text-sm mt-1">
              {formData.visual_sensitivity}
            </div>
          </div>
          
          {/* Preferred Study Time */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              When do you prefer to study?
            </label>
            <select
              name="preferred_study_time"
              value={formData.preferred_study_time}
              onChange={handleInputChange}
              className="w-full p-2 border border-gray-300 rounded"
            >
              <option value="morning">Morning</option>
              <option value="afternoon">Afternoon</option>
              <option value="evening">Evening</option>
              <option value="night">Night</option>
              <option value="varies">It varies</option>
            </select>
          </div>
          
          {/* Notes */}
          <div>
            <label className="block text-gray-700 font-medium mb-2">
              Additional notes about your focus habits (optional)
            </label>
            <textarea
              name="notes"
              value={formData.notes}
              onChange={handleInputChange}
              className="w-full p-2 border border-gray-300 rounded h-24"
              placeholder="E.g., I find it hard to focus after lunch, I work best with background music, etc."
            ></textarea>
          </div>
          
          <button
            type="submit"
            disabled={loading}
            className={`w-full py-2 px-4 rounded font-medium ${
              loading
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-blue-500 hover:bg-blue-600 text-white'
            }`}
          >
            {loading ? 'Submitting...' : 'Submit Assessment'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default FocusAssessment;