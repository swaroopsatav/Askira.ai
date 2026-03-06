import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import RichTextEditor from '../components/forum/RichTextEditor';

function EditThreadPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const { showNotification } = useNotification();

  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Fetch thread and categories on component mount
  useEffect(() => {
    const fetchThreadAndCategories = async () => {
      setLoading(true);
      try {
        // Fetch thread
        const threadResponse = await forumAPI.getThread(id);
        const thread = threadResponse.data;

        // Check if user is authorized to edit this thread
        if (currentUser && (currentUser.id === thread.author.id || currentUser.role === 'admin')) {
          setTitle(thread.title);
          setContent(thread.content);
          setCategoryId(thread.category);

          // Fetch categories
          const categoriesResponse = await forumAPI.getCategories();
          setCategories(categoriesResponse.data);

          setLoading(false);
        } else {
          // User is not authorized to edit this thread
          showNotification('You are not authorized to edit this thread', 'error');
          navigate(`/forum/thread/${id}`);
        }
      } catch (err) {
        setError('Failed to load thread');
        setLoading(false);
        console.error(err);
      }
    };

    fetchThreadAndCategories();
  }, [id, currentUser, navigate, showNotification]);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!title.trim() || !content.trim() || !categoryId) {
      showNotification('Please fill in all fields', 'error');
      return;
    }

    setSubmitting(true);
    try {
      await forumAPI.updateThread(id, {
        title,
        content,
        category: categoryId
      });

      showNotification('Thread updated successfully', 'success');
      navigate(`/forum/thread/${id}`);
    } catch (err) {
      setError('Failed to update thread');
      showNotification('Failed to update thread', 'error');
      console.error(err);
      setSubmitting(false);
    }
  };

  // Redirect if user is not logged in
  useEffect(() => {
    if (!currentUser) {
      navigate('/login', { state: { from: `/forum/edit-thread/${id}` } });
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
        <Link to={`/forum/thread/${id}`} className="text-indigo-600 hover:text-indigo-800">
          &larr; Back to Thread
        </Link>
      </div>

      <div className="bg-white shadow-md rounded-lg overflow-hidden">
        <div className="p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-6">Edit Thread</h1>

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label htmlFor="category" className="block text-gray-700 font-medium mb-2">
                Category
              </label>
              <select
                id="category"
                value={categoryId}
                onChange={(e) => setCategoryId(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              >
                <option value="">Select a category</option>
                {categories.map(category => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="mb-4">
              <label htmlFor="title" className="block text-gray-700 font-medium mb-2">
                Title
              </label>
              <input
                type="text"
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="Enter thread title"
                required
              />
            </div>

            <div className="mb-6">
              <label htmlFor="content" className="block text-gray-700 font-medium mb-2">
                Content
              </label>
              <RichTextEditor
                value={content}
                onChange={setContent}
                placeholder="Write your thread content here..."
              />
            </div>

            <div className="flex items-center justify-end">
              <Link
                to={`/forum/thread/${id}`}
                className="mr-4 px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
              >
                Cancel
              </Link>
              <button
                type="submit"
                disabled={submitting}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
              >
                {submitting ? 'Updating...' : 'Update Thread'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default EditThreadPage;
