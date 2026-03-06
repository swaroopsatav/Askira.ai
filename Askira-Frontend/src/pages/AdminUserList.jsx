import React, { useState, useEffect } from 'react';
import adminAPI from '../services/adminAPI';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

const AdminUserList = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [plans, setPlans] = useState([]);
  const [filters, setFilters] = useState({
    name: '',
    email: '',
    plan: '',
    status: ''
  });
  const { currentUser } = useAuth();
  const navigate = useNavigate();

  // Optional: Uncomment this if you want to restrict access
  // useEffect(() => {
  //   if (currentUser && !currentUser.is_staff) {
  //     navigate('/admin/dashboard');
  //   }
  // }, [currentUser, navigate]);

  useEffect(() => {
    const fetchPlans = async () => {
      try {
        const response = await adminAPI.getPlans();
        setPlans(response?.data?.results || response?.data || []);
      } catch (error) {
        console.error('Error fetching plans:', error);
      }
    };

    fetchPlans();
  }, []);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const activeFilters = Object.entries(filters).reduce((acc, [key, value]) => {
        if (value) acc[key] = value;
        return acc;
      }, {});
      const response = await adminAPI.getUsers(activeFilters);
      setUsers(response?.data?.results || response?.data || []);
      setError('');
    } catch (error) {
      console.error('Error fetching users:', error);
      setError('Failed to fetch users. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const applyFilters = (e) => {
    e.preventDefault();
    fetchUsers();
  };

  const handleDeleteUser = async (userId) => {
    if (window.confirm('Are you sure you want to delete this user?')) {
      try {
        await adminAPI.deleteUser(userId);
        setUsers(users.filter(user => user.id !== userId));
      } catch (error) {
        console.error('Error deleting user:', error);
        setError('Failed to delete user. Please try again later.');
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">User Management</h1>
        <button
          onClick={() => navigate('/adduser')}
          className="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded"
        >
          Add User
        </button>
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      <div className="bg-white shadow-md rounded px-8 pt-6 pb-8 mb-4">
        <h2 className="text-lg font-semibold mb-4">Filter Users</h2>
        <form onSubmit={applyFilters} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="name">Name</label>
            <input
              className="shadow border rounded w-full py-2 px-3"
              id="name"
              type="text"
              name="name"
              placeholder="Filter by name"
              value={filters.name}
              onChange={handleFilterChange}
            />
          </div>

          <div>
            <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="email">Email</label>
            <input
              className="shadow border rounded w-full py-2 px-3"
              id="email"
              type="text"
              name="email"
              placeholder="Filter by email"
              value={filters.email}
              onChange={handleFilterChange}
            />
          </div>

          <div>
            <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="plan">Plan</label>
            <select
              className="shadow border rounded w-full py-2 px-3"
              id="plan"
              name="plan"
              value={filters.plan}
              onChange={handleFilterChange}
            >
              <option value="">All Plans</option>
              {plans.map(plan => (
                <option key={plan.id || plan.name} value={plan.name}>
                  {plan.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="status">Status</label>
            <select
              className="shadow border rounded w-full py-2 px-3"
              id="status"
              name="status"
              value={filters.status}
              onChange={handleFilterChange}
            >
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
          </div>

          <div className="col-span-1 md:col-span-2 lg:col-span-4 flex justify-end">
            <button
              type="submit"
              className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded"
            >
              Apply Filters
            </button>
          </div>
        </form>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full bg-white border border-gray-200">
          <thead>
            <tr>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Username</th>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Nickname</th>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
              <th className="px-6 py-3 border-b bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.length > 0 ? (
              users.map((user) => (
                <tr key={user.id}>
                  <td className="px-6 py-4 border-b">{user.username}</td>
                  <td className="px-6 py-4 border-b">{user.nickname || 'N/A'}</td>
                  <td className="px-6 py-4 border-b">{user.email}</td>
                  <td className="px-6 py-4 border-b">
                    <span className={`px-2 inline-flex text-xs font-semibold rounded-full ${
                      user.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {user.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="px-6 py-4 border-b">
                    {user.is_superuser ? 'Admin' : user.is_staff ? 'Staff' : 'User'}
                  </td>
                  <td className="px-6 py-4 border-b text-sm font-medium">
                    <button
                      onClick={() => navigate(`/admin/users/edit/${user.id}`)}
                      className="text-indigo-600 hover:text-indigo-900 mr-4"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => handleDeleteUser(user.id)}
                      className="text-red-600 hover:text-red-900"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td
                  colSpan="6"
                  className="px-6 py-4 border-b text-center text-gray-500"
                >
                  No users found
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default AdminUserList;
