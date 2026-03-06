import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useNotification } from '../contexts/NotificationContext';
import forumAPI from '../services/forumAPI';
import RichTextEditor from '../components/forum/RichTextEditor';
import { 
  ThumbsUp, MessageCircle, Flag, Edit, Trash2, 
  Lock, Unlock, Pin, PinOff, CheckCircle, AlertTriangle, User
} from 'lucide-react';

function ThreadPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const { showNotification } = useNotification();

  const [thread, setThread] = useState(null);
  const [replies, setReplies] = useState([]);
  const [replyContent, setReplyContent] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [showReportModal, setShowReportModal] = useState(false);
  const [reportReason, setReportReason] = useState('spam');
  const [reportDetails, setReportDetails] = useState('');
  const [reportType, setReportType] = useState('thread');
  const [reportItemId, setReportItemId] = useState(null);

  // Fetch thread and replies
  useEffect(() => {
    const fetchThreadAndReplies = async () => {
      setLoading(true);
      try {
        const threadResponse = await forumAPI.getThread(id);
        setThread(threadResponse.data);

        const repliesResponse = await forumAPI.getReplies(id);
        setReplies(repliesResponse.data);

        setLoading(false);
      } catch (err) {
        setError('Failed to load thread');
        setLoading(false);
        console.error(err);
      }
    };

    fetchThreadAndReplies();
  }, [id]);

  const handleReplySubmit = async (e) => {
    e.preventDefault();
    if (!replyContent.trim()) return;

    setSubmitting(true);
    try {
      const response = await forumAPI.createReply({
        thread: id,
        content: replyContent
      });

      setReplies([...replies, response.data]);
      setReplyContent('');
      showNotification('Reply posted successfully', 'success');
    } catch (err) {
      showNotification('Failed to post reply', 'error');
      console.error(err);
    } finally {
      setSubmitting(false);
    }
  };

  const handleLikeThread = async () => {
    if (!currentUser) {
      showNotification('Please log in to like threads', 'info');
      return;
    }

    try {
      await forumAPI.likeThread(id);
      // Refresh thread to get updated likes count
      const response = await forumAPI.getThread(id);
      setThread(response.data);
    } catch (err) {
      showNotification('Failed to like thread', 'error');
      console.error(err);
    }
  };

  const handleLikeReply = async (replyId) => {
    if (!currentUser) {
      showNotification('Please log in to like replies', 'info');
      return;
    }

    try {
      await forumAPI.likeReply(replyId);
      // Refresh replies to get updated likes count
      const response = await forumAPI.getReplies(id);
      setReplies(response.data);
    } catch (err) {
      showNotification('Failed to like reply', 'error');
      console.error(err);
    }
  };

  const handleDeleteThread = async () => {
    if (!window.confirm('Are you sure you want to delete this thread?')) return;

    try {
      await forumAPI.deleteThread(id);
      showNotification('Thread deleted successfully', 'success');
      navigate('/forum');
    } catch (err) {
      showNotification('Failed to delete thread', 'error');
      console.error(err);
    }
  };

  const handleDeleteReply = async (replyId) => {
    if (!window.confirm('Are you sure you want to delete this reply?')) return;

    try {
      await forumAPI.deleteReply(replyId);
      // Remove the deleted reply from the state
      setReplies(replies.filter(reply => reply.id !== replyId));
      showNotification('Reply deleted successfully', 'success');
    } catch (err) {
      showNotification('Failed to delete reply', 'error');
      console.error(err);
    }
  };

  const handleToggleThreadLock = async () => {
    try {
      await forumAPI.updateThread(id, { is_locked: !thread.is_locked });
      // Refresh thread
      const response = await forumAPI.getThread(id);
      setThread(response.data);
      showNotification(`Thread ${thread.is_locked ? 'unlocked' : 'locked'} successfully`, 'success');
    } catch (err) {
      showNotification('Failed to update thread', 'error');
      console.error(err);
    }
  };

  const handleToggleThreadPin = async () => {
    try {
      await forumAPI.updateThread(id, { is_pinned: !thread.is_pinned });
      // Refresh thread
      const response = await forumAPI.getThread(id);
      setThread(response.data);
      showNotification(`Thread ${thread.is_pinned ? 'unpinned' : 'pinned'} successfully`, 'success');
    } catch (err) {
      showNotification('Failed to update thread', 'error');
      console.error(err);
    }
  };

  const handleMarkAsSolution = async (replyId) => {
    try {
      await forumAPI.updateReply(replyId, { is_solution: true });
      // Refresh replies
      const response = await forumAPI.getReplies(id);
      setReplies(response.data);
      showNotification('Reply marked as solution', 'success');
    } catch (err) {
      showNotification('Failed to mark reply as solution', 'error');
      console.error(err);
    }
  };

  const openReportModal = (type, itemId) => {
    setReportType(type);
    setReportItemId(itemId);
    setShowReportModal(true);
  };

  const handleReportSubmit = async (e) => {
    e.preventDefault();

    try {
      const reportData = {
        content_type: reportType,
        reason: reportReason,
        details: reportDetails
      };

      if (reportType === 'thread') {
        reportData.thread = reportItemId;
      } else {
        reportData.reply = reportItemId;
      }

      await forumAPI.createReport(reportData);
      setShowReportModal(false);
      setReportReason('spam');
      setReportDetails('');
      showNotification('Report submitted successfully', 'success');
    } catch (err) {
      showNotification('Failed to submit report', 'error');
      console.error(err);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto py-8 px-4">
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
        <Link to="/forum" className="mt-4 inline-block text-indigo-600 hover:text-indigo-800">
          Back to Forum
        </Link>
      </div>
    );
  }

  if (!thread) {
    return (
      <div className="container mx-auto py-8 px-4">
        <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded">
          Thread not found
        </div>
        <Link to="/forum" className="mt-4 inline-block text-indigo-600 hover:text-indigo-800">
          Back to Forum
        </Link>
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

      {/* Thread */}
      <div className="bg-white shadow-md rounded-lg overflow-hidden mb-6">
        <div className="p-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">{thread.title}</h1>
              <div className="flex items-center text-sm text-gray-500 mb-4">
                <div className="flex items-center">
                  {thread.author.profile_picture ? (
                    <img 
                      src={thread.author.profile_picture} 
                      alt={thread.author.username || thread.author.nickname} 
                      className="w-8 h-8 rounded-full mr-2 object-cover"
                    />
                  ) : (
                    <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center mr-2">
                      <User size={16} className="text-indigo-600" />
                    </div>
                  )}
                  <span>Posted by {thread.author.username || thread.author.nickname}</span>
                </div>
                <span className="mx-2">&bull;</span>
                <span>{new Date(thread.created_at).toLocaleString()}</span>
                {thread.is_pinned && (
                  <>
                    <span className="mx-2">&bull;</span>
                    <Pin size={16} className="text-yellow-500 mr-1" />
                    <span>Pinned</span>
                  </>
                )}
                {thread.is_locked && (
                  <>
                    <span className="mx-2">&bull;</span>
                    <Lock size={16} className="text-red-500 mr-1" />
                    <span>Locked</span>
                  </>
                )}
              </div>
            </div>
            <div className="flex space-x-2">
              {currentUser && (
                <button
                  onClick={handleLikeThread}
                  className="flex items-center text-gray-500 hover:text-indigo-600"
                >
                  <ThumbsUp size={18} className="mr-1" />
                  <span>{thread.likes_count}</span>
                </button>
              )}
              {currentUser && (currentUser.id === thread.author.id || currentUser.role === 'admin') && (
                <>
                  <Link
                    to={`/forum/edit-thread/${thread.id}`}
                    className="text-gray-500 hover:text-indigo-600"
                  >
                    <Edit size={18} />
                  </Link>
                  <button
                    onClick={handleDeleteThread}
                    className="text-gray-500 hover:text-red-600"
                  >
                    <Trash2 size={18} />
                  </button>
                </>
              )}
              {currentUser && currentUser.role === 'admin' && (
                <>
                  <button
                    onClick={handleToggleThreadLock}
                    className="text-gray-500 hover:text-indigo-600"
                    title={thread.is_locked ? "Unlock thread" : "Lock thread"}
                  >
                    {thread.is_locked ? <Unlock size={18} /> : <Lock size={18} />}
                  </button>
                  <button
                    onClick={handleToggleThreadPin}
                    className="text-gray-500 hover:text-indigo-600"
                    title={thread.is_pinned ? "Unpin thread" : "Pin thread"}
                  >
                    {thread.is_pinned ? <PinOff size={18} /> : <Pin size={18} />}
                  </button>
                </>
              )}
              {currentUser && (
                <button
                  onClick={() => openReportModal('thread', thread.id)}
                  className="text-gray-500 hover:text-red-600"
                  title="Report thread"
                >
                  <Flag size={18} />
                </button>
              )}
            </div>
          </div>
          <div className="prose max-w-none mt-4">
            <div dangerouslySetInnerHTML={{ __html: thread.content }} />
          </div>
        </div>
      </div>

      {/* Replies */}
      <div className="mb-6">
        <h2 className="text-xl font-semibold mb-4 text-gray-800">
          Replies ({replies.length})
        </h2>

        {replies.length === 0 ? (
          <div className="bg-gray-100 p-6 rounded-lg text-center">
            <p className="text-gray-600">No replies yet. Be the first to reply!</p>
          </div>
        ) : (
          <div className="space-y-4">
            {replies.map(reply => (
              <div key={reply.id} className={`bg-white shadow-md rounded-lg overflow-hidden ${reply.is_solution ? 'border-2 border-green-500' : ''}`}>
                <div className="p-6">
                  <div className="flex justify-between items-start">
                    <div className="flex items-center text-sm text-gray-500 mb-2">
                      <div className="flex items-center">
                        {reply.author.profile_picture ? (
                          <img 
                            src={reply.author.profile_picture} 
                            alt={reply.author.username || reply.author.nickname} 
                            className="w-8 h-8 rounded-full mr-2 object-cover"
                          />
                        ) : (
                          <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center mr-2">
                            <User size={16} className="text-indigo-600" />
                          </div>
                        )}
                        <span>Posted by {reply.author.username || reply.author.nickname}</span>
                      </div>
                      <span className="mx-2">&bull;</span>
                      <span>{new Date(reply.created_at).toLocaleString()}</span>
                      {reply.is_solution && (
                        <>
                          <span className="mx-2">&bull;</span>
                          <CheckCircle size={16} className="text-green-500 mr-1" />
                          <span className="text-green-500">Solution</span>
                        </>
                      )}
                    </div>
                    <div className="flex space-x-2">
                      {currentUser && (
                        <button
                          onClick={() => handleLikeReply(reply.id)}
                          className="flex items-center text-gray-500 hover:text-indigo-600"
                        >
                          <ThumbsUp size={18} className="mr-1" />
                          <span>{reply.likes_count}</span>
                        </button>
                      )}
                      {currentUser && (currentUser.id === reply.author.id || currentUser.role === 'admin') && (
                        <>
                          <Link
                            to={`/forum/edit-reply/${reply.id}`}
                            className="text-gray-500 hover:text-indigo-600"
                          >
                            <Edit size={18} />
                          </Link>
                          <button
                            onClick={() => handleDeleteReply(reply.id)}
                            className="text-gray-500 hover:text-red-600"
                          >
                            <Trash2 size={18} />
                          </button>
                        </>
                      )}
                      {currentUser && currentUser.id === thread.author.id && !reply.is_solution && (
                        <button
                          onClick={() => handleMarkAsSolution(reply.id)}
                          className="text-gray-500 hover:text-green-600"
                          title="Mark as solution"
                        >
                          <CheckCircle size={18} />
                        </button>
                      )}
                      {currentUser && (
                        <button
                          onClick={() => openReportModal('reply', reply.id)}
                          className="text-gray-500 hover:text-red-600"
                          title="Report reply"
                        >
                          <Flag size={18} />
                        </button>
                      )}
                    </div>
                  </div>
                  <div className="prose max-w-none mt-2">
                    <div dangerouslySetInnerHTML={{ __html: reply.content }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Reply Form */}
      {currentUser && !thread.is_locked && (
        <div className="bg-white shadow-md rounded-lg overflow-hidden">
          <div className="p-6">
            <h3 className="text-lg font-semibold mb-4 text-gray-800">Post a Reply</h3>
            <form onSubmit={handleReplySubmit}>
              <div className="mb-4">
                <RichTextEditor
                  value={replyContent}
                  onChange={setReplyContent}
                  placeholder="Write your reply here..."
                />
              </div>
              <button
                type="submit"
                disabled={submitting || !replyContent.trim()}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
              >
                {submitting ? 'Posting...' : 'Post Reply'}
              </button>
            </form>
          </div>
        </div>
      )}

      {currentUser && thread.is_locked && (
        <div className="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded flex items-center">
          <AlertTriangle size={18} className="mr-2" />
          This thread is locked. New replies cannot be added.
        </div>
      )}

      {!currentUser && (
        <div className="bg-gray-100 p-6 rounded-lg text-center">
          <p className="text-gray-600">Please <Link to="/login" className="text-indigo-600 hover:text-indigo-800">log in</Link> to reply to this thread.</p>
        </div>
      )}

      {/* Report Modal */}
      {showReportModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold mb-4">Report {reportType === 'thread' ? 'Thread' : 'Reply'}</h3>
            <form onSubmit={handleReportSubmit}>
              <div className="mb-4">
                <label className="block text-gray-700 mb-2">Reason</label>
                <select
                  value={reportReason}
                  onChange={(e) => setReportReason(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="spam">Spam</option>
                  <option value="offensive">Offensive Content</option>
                  <option value="inappropriate">Inappropriate Content</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div className="mb-4">
                <label className="block text-gray-700 mb-2">Details</label>
                <textarea
                  value={reportDetails}
                  onChange={(e) => setReportDetails(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  rows="3"
                  placeholder="Please provide additional details..."
                ></textarea>
              </div>
              <div className="flex justify-end space-x-2">
                <button
                  type="button"
                  onClick={() => setShowReportModal(false)}
                  className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                >
                  Submit Report
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default ThreadPage;
