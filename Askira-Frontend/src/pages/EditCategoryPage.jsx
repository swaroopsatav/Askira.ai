import React, { useState, useEffect } from 'react';
import { Link, useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import forumAPI from '../services/forumAPI';
import { useNotification } from '../contexts/NotificationContext';

function EditCategoryPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const { currentUser } = useAuth();
    const { showNotification } = useNotification();
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        order: 0
    });
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState('');

    // Redirect if not admin
    useEffect(() => {
        if (currentUser && currentUser.role !== 'admin') {
            navigate('/forum');
            showNotification('You do not have permission to edit categories', 'error');
        }
    }, [currentUser, navigate, showNotification]);

    // Fetch category data
    useEffect(() => {
        const fetchCategory = async () => {
            try {
                const response = await forumAPI.getCategory(id);
                const categoryData = response.data;
                setFormData({
                    name: categoryData.name || '',
                    description: categoryData.description || '',
                    order: categoryData.order || 0
                });
                setLoading(false);
            } catch (err) {
                console.error('Error fetching category:', err);
                setError('Failed to load category data');
                setLoading(false);
            }
        };

        if (currentUser && currentUser.role === 'admin') {
            fetchCategory();
        }
    }, [id, currentUser]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prevState => ({
            ...prevState,
            [name]: name === 'order' ? parseInt(value, 10) || 0 : value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSubmitting(true);
        setError('');

        try {
            await forumAPI.updateCategory(id, formData);
            showNotification('Category updated successfully', 'success');
            navigate(`/forum/category/${id}`);
        } catch (err) {
            console.error('Error updating category:', err);
            setError(err.response?.data?.message || 'Failed to update category');
            setSubmitting(false);
        }
    };

    if (!currentUser || currentUser.role !== 'admin') {
        return null; // Don't render anything while redirecting
    }

    if (loading) {
        return (
            <div className="container mx-auto py-8 px-4">
                <div className="flex justify-center items-center h-40">
                    <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
                </div>
            </div>
        );
    }

    return (
        <div className="container mx-auto py-8 px-4">
            <Link to={`/forum/category/${id}`} className="text-indigo-600 hover:text-indigo-800 mb-4 inline-block">
                &larr; Back to Category
            </Link>
            
            <h1 className="text-3xl font-bold text-gray-900 mb-6">Edit Category</h1>
            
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
                        disabled={submitting}
                    >
                        {submitting ? 'Updating...' : 'Update Category'}
                    </button>
                    <Link
                        to={`/forum/category/${id}`}
                        className="inline-block align-baseline font-bold text-sm text-indigo-600 hover:text-indigo-800"
                    >
                        Cancel
                    </Link>
                </div>
            </form>
        </div>
    );
}

export default EditCategoryPage;