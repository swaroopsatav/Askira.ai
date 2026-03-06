import React, {useState, useEffect} from 'react';
import {Link, useNavigate} from 'react-router-dom';
import {useAuth} from '../contexts/AuthContext';
import {useNotification} from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import RichTextEditor from '../components/forum/RichTextEditor';

function NewThreadPage() {
    const navigate = useNavigate();
    const {currentUser} = useAuth();
    const {showNotification} = useNotification();

    const [title, setTitle] = useState('');
    const [content, setContent] = useState('');
    const [categoryId, setCategoryId] = useState('');
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(false);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState('');

    // Fetch categories on component mount
    useEffect(() => {
        const fetchCategories = async () => {
            setLoading(true);
            try {
                const response = await forumAPI.getCategories();

                // Handle different response formats
                let categoriesData;
                if (Array.isArray(response.data)) {
                    categoriesData = response.data;
                } else if (response.data && typeof response.data === 'object') {
                    if (Array.isArray(response.data.results)) {
                        categoriesData = response.data.results;
                    } else if (Array.isArray(response.data.data)) {
                        categoriesData = response.data.data;
                    } else if (response.data.categories && Array.isArray(response.data.categories)) {
                        categoriesData = response.data.categories;
                    } else {
                        const possibleArrays = Object.values(response.data).filter(Array.isArray);
                        if (possibleArrays.length > 0) {
                            categoriesData = possibleArrays[0];
                        } else {
                            throw new Error('No valid categories found in response');
                        }
                    }
                } else {
                    throw new Error('Invalid data format received from server');
                }

                if (categoriesData && categoriesData.length > 0) {
                    setCategories(categoriesData);
                    setCategoryId(categoriesData[0].id);
                } else {
                    throw new Error('No categories available');
                }
            } catch (err) {
                setError(err.message || 'Failed to load categories');
                showNotification('Failed to load categories', 'error');
                console.error('Categories fetch error:', err);
            } finally {
                setLoading(false);
            }
        };

        fetchCategories();
    }, [showNotification]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!title.trim() || !content.trim() || !categoryId) {
            showNotification('Please fill in all fields', 'error');
            return;
        }

        setSubmitting(true);
        try {
            const response = await forumAPI.createThread({
                title: title.trim(),
                content: content.trim(),
                category: categoryId
            });

            showNotification('Thread created successfully', 'success');
            navigate(`/forum/thread/${response.data.id}`);
        } catch (err) {
            setError('Failed to create thread');
            showNotification('Failed to create thread', 'error');
            console.error(err);
            setSubmitting(false);
        }
    };

    // Redirect if user is not logged in
    useEffect(() => {
        if (!currentUser) {
            navigate('/login', {state: {from: '/forum/new-thread'}});
        }
    }, [currentUser, navigate]);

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
                <Link to="/forum" className="text-indigo-600 hover:text-indigo-800">
                    &larr; Back to Forum
                </Link>
            </div>

            <div className="bg-white shadow-md rounded-lg overflow-hidden">
                <div className="p-6">
                    <h1 className="text-2xl font-bold text-gray-900 mb-6">Create New Thread</h1>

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
                                to="/forum"
                                className="mr-4 px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                            >
                                Cancel
                            </Link>
                            <button
                                type="submit"
                                disabled={submitting}
                                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
                            >
                                {submitting ? 'Creating...' : 'Create Thread'}
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
}

export default NewThreadPage;