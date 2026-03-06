import React, { useState, useEffect, useMemo } from 'react';
import adminAPI from '../services/adminAPI';
import { useAuth } from '../contexts/AuthContext';
import { FaEdit, FaTrash, FaPlus, FaEye } from 'react-icons/fa';
import ReactQuill from 'react-quill';
import 'react-quill/dist/quill.snow.css';

const AdminStaticPagesPage = () => {
  const [pages, setPages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showEditor, setShowEditor] = useState(false);
  const [currentPage, setCurrentPage] = useState(null);
  const [title, setTitle] = useState('');
  const [slug, setSlug] = useState('');
  const [content, setContent] = useState('');
  const [isPublished, setIsPublished] = useState(true);
  const [editorMode, setEditorMode] = useState('create'); // 'create', 'edit', 'view'
  const [searchTerm, setSearchTerm] = useState('');
  const { currentUser } = useAuth();

  useEffect(() => {
    fetchPages();
  }, []);

  const fetchPages = async () => {
    try {
      setLoading(true);
      const response = await adminAPI.getStaticPages();
      setPages(response.data || []);
      setError(null);
    } catch (err) {
      console.error('Error fetching static pages:', err);
      setError('Failed to load static pages. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePage = () => {
    setEditorMode('create');
    setCurrentPage(null);
    setTitle('');
    setSlug('');
    setContent('');
    setIsPublished(true);
    setShowEditor(true);
    setError(null);
  };

  const handleEditPage = (page) => {
    setEditorMode('edit');
    setCurrentPage(page);
    setTitle(page.title);
    setSlug(page.slug);
    setContent(page.content);
    setIsPublished(page.is_published);
    setShowEditor(true);
    setError(null);
  };

  const handleViewPage = (page) => {
    setEditorMode('view');
    setCurrentPage(page);
    setTitle(page.title);
    setSlug(page.slug);
    setContent(page.content);
    setIsPublished(page.is_published);
    setShowEditor(true);
    setError(null);
  };

  const handleSavePage = async () => {
    if (!title.trim() || !content.trim()) {
      setError('Title and content are required');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const pageData = {
        title: title.trim(),
        slug: slug.trim() || undefined,
        content,
        is_published: isPublished,
      };

      if (editorMode === 'create') {
        await adminAPI.createStaticPage(pageData);
      } else if (editorMode === 'edit' && currentPage?.id) {
        await adminAPI.updateStaticPage(currentPage.id, pageData);
      } else {
        setError('Invalid operation');
        return;
      }

      await fetchPages();
      setShowEditor(false);
    } catch (err) {
      console.error('Error saving page:', err);
      setError('Failed to save page. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const handleDeletePage = async (pageId) => {
    if (!window.confirm('Are you sure you want to delete this page?')) {
      return;
    }

    try {
      setLoading(true);
      await adminAPI.deleteStaticPage(pageId);
      await fetchPages();
      setError(null);
    } catch (err) {
      console.error('Error deleting page:', err);
      setError('Failed to delete page. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  const filteredPages = useMemo(() => {
    return pages.filter(page =>
      page.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      page.slug.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [pages, searchTerm]);

  const modules = {
    toolbar: [
      [{ header: [1, 2, 3, 4, 5, 6, false] }],
      ['bold', 'italic', 'underline', 'strike'],
      [{ list: 'ordered' }, { list: 'bullet' }],
      [{ indent: '-1' }, { indent: '+1' }],
      [{ color: [] }, { background: [] }],
      ['link', 'image'],
      ['clean'],
    ],
  };

  const formats = [
    'header',
    'bold', 'italic', 'underline', 'strike',
    'list', 'bullet', 'indent',
    'color', 'background',
    'link', 'image',
  ];

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <h2 className="text-3xl font-bold text-gray-800 mb-6">Static Pages</h2>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4" role="alert">
          {error}
        </div>
      )}

      {!showEditor ? (
        <>
          <div className="flex justify-between items-center mb-6">
            <div className="relative w-64">
              <label htmlFor="search-pages" className="sr-only">Search pages</label>
              <input
                id="search-pages"
                type="text"
                placeholder="Search pages..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full p-2 pl-8 border border-gray-300 rounded-md"
                disabled={loading}
              />
              <span className="absolute left-2 top-2.5 text-gray-400 pointer-events-none">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                  <path fillRule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clipRule="evenodd" />
                </svg>
              </span>
            </div>
            <button
              onClick={handleCreatePage}
              disabled={loading}
              className="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded flex items-center disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FaPlus className="mr-2" /> New Page
            </button>
          </div>

          {loading ? (
            <div className="flex justify-center items-center h-64" aria-busy="true">
              <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500" />
            </div>
          ) : (
            <div className="bg-white shadow-md rounded-lg overflow-hidden">
              <table className="min-w-full divide-y divide-gray-200" role="grid" aria-label="Static Pages">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Title</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Slug</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Last Updated</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {filteredPages.length > 0 ? (
                    filteredPages.map((page) => (
                      <tr key={page.id}>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{page.title}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{page.slug}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                            page.is_published ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                          }`}>
                            {page.is_published ? 'Published' : 'Draft'}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {page.updated_at ? new Date(page.updated_at).toLocaleString() : 'N/A'}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                          <button
                            onClick={() => handleViewPage(page)}
                            className="text-blue-600 hover:text-blue-900 mr-3"
                            title="View"
                            aria-label={`View page ${page.title}`}
                          >
                            <FaEye />
                          </button>
                          <button
                            onClick={() => handleEditPage(page)}
                            className="text-indigo-600 hover:text-indigo-900 mr-3"
                            title="Edit"
                            aria-label={`Edit page ${page.title}`}
                          >
                            <FaEdit />
                          </button>
                          <button
                            onClick={() => handleDeletePage(page.id)}
                            className="text-red-600 hover:text-red-900"
                            title="Delete"
                            aria-label={`Delete page ${page.title}`}
                          >
                            <FaTrash />
                          </button>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan="5" className="px-6 py-4 text-center text-sm text-gray-500">
                        No pages found
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </>
      ) : (
        <div className="bg-white shadow-md rounded-lg p-6" role="region" aria-live="polite">
          <h3 className="text-xl font-semibold text-gray-700 mb-4">
            {editorMode === 'create' ? 'Create New Page' :
              editorMode === 'edit' ? 'Edit Page' : 'View Page'}
          </h3>

          <div className="mb-4">
            <label htmlFor="page-title" className="block text-sm font-medium text-gray-700 mb-1">Title</label>
            <input
              id="page-title"
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              disabled={editorMode === 'view'}
              className="w-full p-2 border border-gray-300 rounded-md"
              placeholder="Page Title"
            />
          </div>

          <div className="mb-4">
            <label htmlFor="page-slug" className="block text-sm font-medium text-gray-700 mb-1">Slug (optional)</label>
            <input
              id="page-slug"
              type="text"
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
              disabled={editorMode === 'view'}
              className="w-full p-2 border border-gray-300 rounded-md"
              placeholder="page-slug (leave empty for auto-generation)"
            />
          </div>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">Content</label>
            {editorMode === 'view' ? (
              <div
                className="prose max-w-none border border-gray-300 rounded-md p-4 bg-gray-50 overflow-auto"
                dangerouslySetInnerHTML={{ __html: content }}
              />
            ) : (
              <ReactQuill
                value={content}
                onChange={setContent}
                modules={modules}
                formats={formats}
                theme="snow"
                placeholder="Write page content here..."
              />
            )}
          </div>

          {(editorMode === 'create' || editorMode === 'edit') && (
            <div className="mb-4 flex items-center">
              <input
                id="page-published"
                type="checkbox"
                checked={isPublished}
                onChange={() => setIsPublished(!isPublished)}
                className="mr-2"
              />
              <label htmlFor="page-published" className="text-sm font-medium text-gray-700">Published</label>
            </div>
          )}

          <div className="flex justify-end space-x-4">
            <button
              onClick={() => setShowEditor(false)}
              className="bg-gray-300 hover:bg-gray-400 text-gray-800 font-semibold py-2 px-4 rounded"
              type="button"
            >
              Cancel
            </button>

            {(editorMode === 'create' || editorMode === 'edit') && (
              <button
                onClick={handleSavePage}
                disabled={loading}
                className="bg-blue-500 hover:bg-blue-600 text-white font-semibold py-2 px-4 rounded disabled:opacity-50 disabled:cursor-not-allowed"
                type="button"
              >
                {loading ? 'Saving...' : 'Save'}
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminStaticPagesPage;
