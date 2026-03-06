import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import RichTextEditor from '../components/forum/RichTextEditor';

function EditReplyPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const { showNotification } = useNotification();

  const [content, setContent] = useState('');
  const [threadId, setThreadId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Fetch reply on component mount
  useEffect(() => {
    const fetchReply = async () => {
      setLoading(true);
      try {
        // We need to get the reply first
        const response = await forumAPI.getReplies(null);
        const reply = response.data.find(r => r.id === parseInt(id));

        if (!reply) {
          showNotification('Reply not found', 'error');
          navigate('/forum');
          return;
        }

        // Check if user is authorized to edit this reply
        if (currentUser && (currentUser.id === reply.author.id || currentUser.role === 'admin')) {
          setContent(reply.content);
          setThreadId(reply.thread);
          setLoading(false);
        } else {
          // User is not authorized to edit this reply
          showNotification('You are not authorized to edit this reply', 'error');
          navigate(`/forum/thread/${reply.thread}`);
        }
      } catch (err) {
        setError('Failed to load reply');
        setLoading(false);
        console.error(err);
      }
    };

    fetchReply();
  }, [id, currentUser, navigate, showNotification]);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!content.trim()) {
      showNotification('Please enter reply content', 'error');
      return;
    }

    setSubmitting(true);
    try {
      await forumAPI.updateReply(id, {
        content
      });

      showNotification('Reply updated successfully', 'success');
      navigate(`/forum/thread/${threadId}`);
    } catch (err) {
      setError('Failed to update reply');
      showNotification('Failed to update reply', 'error');
      console.error(err);
      setSubmitting(false);
    }
  };

  // Redirect if user is not logged in
  useEffect(() => {
    if (!currentUser) {
      navigate('/login', { state: { from: `/forum/edit-reply/${id}` } });
    }
  }, [currentUser, navigate, id]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  return (
    <div className="container mx-auto py-8 px-4">
      <div className="mb-4">
        <Link to={`/forum/thread/${threadId}`} className="text-indigo-600 hover:text-indigo-800">
          &larr; Back to Thread
        </Link>
      </div>

      <div className="bg-white shadow-md rounded-lg overflow-hidden">
        <div className="p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-6">Edit Reply</h1>

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="mb-6">
              <label htmlFor="content" className="block text-gray-700 font-medium mb-2">
                Content
              </label>
              <RichTextEditor
                value={content}
                onChange={setContent}
                placeholder="Write your reply here..."
              />
            </div>

            <div className="flex items-center justify-end">
              <Link
                to={`/forum/thread/${threadId}`}
                className="mr-4 px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
              >
                Cancel
              </Link>
              <button
                type="submit"
                disabled={submitting}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
              >
                {submitting ? 'Updating...' : 'Update Reply'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default EditReplyPage;
