import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import forumAPI from '../services/forumAPI';
import { useNotification } from '../contexts/NotificationContext';

function NewCategoryPage() {
    const navigate = useNavigate();
    const { currentUser } = useAuth();
    const { showNotification } = useNotification();
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        order: 0
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    // Redirect if not admin
    React.useEffect(() => {
        if (currentUser && currentUser.role !== 'admin') {
            navigate('/forum');
            showNotification('You do not have permission to create categories', 'error');
        }
    }, [currentUser, navigate, showNotification]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prevState => ({
            ...prevState,
            [name]: name === 'order' ? parseInt(value, 10) || 0 : value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await forumAPI.createCategory(formData);
            showNotification('Category created successfully', 'success');
            navigate('/forum');
        } catch (err) {
            console.error('Error creating category:', err);
            setError(err.response?.data?.message || 'Failed to create category');
            setLoading(false);
        }
    };

    if (!currentUser || currentUser.role !== 'admin') {
        return null; // Don't render anything while redirecting
    }

    return (
        <div className="container mx-auto py-8 px-4">
            <Link to="/forum" className="text-indigo-600 hover:text-indigo-800 mb-4 inline-block">
                &larr; Back to Forum
            </Link>
            
            <h1 className="text-3xl font-bold text-gray-900 mb-6">Create New Category</h1>
            
            {error && (
                <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
                    {error}
                </div>
            )}
            
            <form onSubmit={handleSubmit} className="bg-white shadow-md rounded px-8 pt-6 pb-8 mb-4">
                <div className="mb-4">
                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="name">
                        Category Name *
                    </label>
                    <input
                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                        id="name"
                        type="text"
                        name="name"
                        value={formData.name}
                        onChange={handleChange}
                        required
                        placeholder="Enter category name"
                    />
                </div>
                
                <div className="mb-4">
                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="description">
                        Description
                    </label>
                    <textarea
                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                        id="description"
                        name="description"
                        value={formData.description}
                        onChange={handleChange}
                        rows="4"
                        placeholder="Enter category description"
                    />
                </div>
                
                <div className="mb-6">
                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="order">
                        Display Order
                    </label>
                    <input
                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                        id="order"
                        type="number"
                        name="order"
                        value={formData.order}
                        onChange={handleChange}
                        placeholder="Enter display order (lower numbers appear first)"
                    />
                    <p className="text-gray-600 text-xs italic mt-1">
                        Categories are sorted by this order value (lower numbers appear first)
                    </p>
                </div>
                
                <div className="flex items-center justify-between">
                    <button
                        className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-4 rounded focus:outline-none focus:shadow-outline"
                        type="submit"
                        disabled={loading}
                    >
                        {loading ? 'Creating...' : 'Create Category'}
                    </button>
                    <Link
                        to="/forum"
                        className="inline-block align-baseline font-bold text-sm text-indigo-600 hover:text-indigo-800"
                    >
                        Cancel
                    </Link>
                </div>
            </form>
        </div>
    );
}

export default NewCategoryPage;