import React, { useState, useEffect } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import forumAPI from '../services/forumAPI';
import { PlusCircle, MessageCircle, ThumbsUp, Pin, Lock, Edit, Trash2 } from 'lucide-react';

function CategoryPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const { currentUser } = useAuth();
    const [category, setCategory] = useState(null);
    const [threads, setThreads] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    // Fetch category and threads on component mount
    useEffect(() => {
        const fetchCategoryAndThreads = async () => {
            try {
                setLoading(true);
                const categoryResponse = await forumAPI.getCategory(id);
                setCategory(categoryResponse.data);

                const threadsResponse = await forumAPI.getThreads({ category: id });
                setThreads(threadsResponse.data);
                
                setLoading(false);
            } catch (err) {
                setError('Failed to load category data');
                console.error('Error fetching category data:', err);
                setLoading(false);
            }
        };

        fetchCategoryAndThreads();
    }, [id]);

    const handleDeleteCategory = async () => {
        if (window.confirm('Are you sure you want to delete this category? This action cannot be undone.')) {
            try {
                await forumAPI.deleteCategory(id);
                navigate('/forum');
            } catch (err) {
                setError('Failed to delete category');
                console.error('Error deleting category:', err);
            }
        }
    };

    if (loading) {
        return (
            <div className="container mx-auto py-8 px-4">
                <div className="flex justify-center items-center h-40">
                    <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="container mx-auto py-8 px-4">
                <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
                    {error}
                </div>
            </div>
        );
    }

    if (!category) {
        return (
            <div className="container mx-auto py-8 px-4">
                <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded">
                    Category not found
                </div>
            </div>
        );
    }

    return (
        <div className="container mx-auto py-8 px-4">
            <div className="flex justify-between items-center mb-6">
                <div>
                    <Link to="/forum" className="text-indigo-600 hover:text-indigo-800 mb-2 inline-block">
                        &larr; Back to Forum
                    </Link>
                    <h1 className="text-3xl font-bold text-gray-900">{category.name}</h1>
                    <p className="text-gray-600 mt-2">{category.description}</p>
                </div>
                <div className="flex space-x-2">
                    {currentUser && currentUser.role === 'admin' && (
                        <>
                            <Link
                                to={`/forum/edit-category/${id}`}
                                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                            >
                                <Edit size={18} className="mr-2" />
                                Edit Category
                            </Link>
                            <button
                                onClick={handleDeleteCategory}
                                className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                            >
                                <Trash2 size={18} className="mr-2" />
                                Delete Category
                            </button>
                        </>
                    )}
                    {currentUser && (
                        <Link
                            to="/forum/new-thread"
                            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                        >
                            <PlusCircle size={18} className="mr-2" />
                            New Thread
                        </Link>
                    )}
                </div>
            </div>

            {/* Threads */}
            <div>
                <h2 className="text-xl font-semibold mb-3 text-gray-800">Threads</h2>

                {threads.length === 0 ? (
                    <div className="bg-gray-100 p-6 rounded-lg text-center">
                        <p className="text-gray-600">No threads found in this category.</p>
                        {currentUser && (
                            <Link
                                to="/forum/new-thread"
                                className="inline-flex items-center mt-4 px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                            >
                                <PlusCircle size={18} className="mr-2" />
                                Create the first thread
                            </Link>
                        )}
                    </div>
                ) : (
                    <div className="bg-white shadow overflow-hidden sm:rounded-md">
                        <ul className="divide-y divide-gray-200">
                            {threads.map(thread => (
                                <li key={thread.id}>
                                    <Link to={`/forum/thread/${thread.id}`} className="block hover:bg-gray-50">
                                        <div className="px-4 py-4 sm:px-6">
                                            <div className="flex items-center justify-between">
                                                <div className="flex items-center">
                                                    {thread.is_pinned && (
                                                        <Pin size={16} className="text-yellow-500 mr-2" />
                                                    )}
                                                    {thread.is_locked && (
                                                        <Lock size={16} className="text-red-500 mr-2" />
                                                    )}
                                                    <p className="text-lg font-medium text-indigo-600 truncate">
                                                        {thread.title}
                                                    </p>
                                                </div>
                                                <div className="flex items-center text-sm text-gray-500">
                                                    <div className="flex items-center mr-4">
                                                        <MessageCircle size={16} className="mr-1" />
                                                        {thread.replies_count}
                                                    </div>
                                                    <div className="flex items-center">
                                                        <ThumbsUp size={16} className="mr-1" />
                                                        {thread.likes_count}
                                                    </div>
                                                </div>
                                            </div>
                                            <div className="mt-2 sm:flex sm:justify-between">
                                                <div className="sm:flex">
                                                    <p className="flex items-center text-sm text-gray-500">
                                                        Posted by {thread.author?.username || thread.author?.nickname || 'Unknown'}
                                                    </p>
                                                </div>
                                                <div className="mt-2 flex items-center text-sm text-gray-500 sm:mt-0">
                                                    <p>
                                                        {new Date(thread.created_at).toLocaleDateString()}
                                                    </p>
                                                </div>
                                            </div>
                                        </div>
                                    </Link>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>
        </div>
    );
}

export default CategoryPage;