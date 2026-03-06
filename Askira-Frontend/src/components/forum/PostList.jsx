import React, { useEffect, useState } from 'react';
import axios from 'axios';

// Dummy subcomponents - replace with actual implementations
const ProfileAvatar = ({ avatar, nickname, username }) => (
  <div style={{ display: 'flex', alignItems: 'center', marginBottom: 4 }}>
    {avatar && (
      <img
        src={avatar}
        alt="avatar"
        style={{ width: 32, height: 32, borderRadius: '50%', marginRight: 8 }}
      />
    )}
    <strong>{nickname || username}</strong>
  </div>
);

const PostModerationTools = ({ post, isModerator, onEdit, onDelete, onFlag }) => {
  if (!isModerator) return null;

  return (
    <div style={{ marginTop: 8 }}>
      <button onClick={onEdit}>Edit</button>{' '}
      <button onClick={onDelete}>Delete</button>{' '}
      <button onClick={onFlag}>Flag</button>
    </div>
  );
};

const PostList = ({ topicId, currentUser, isModerator }) => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!topicId) return;

    setLoading(true);
    axios
      .get(`/api/community/topics/${topicId}/posts/`)
      .then((res) => setPosts(res.data))
      .catch(() => setPosts([]))
      .finally(() => setLoading(false));
  }, [topicId]);

  const handleEdit = (post) => {
    console.log('Edit post', post);
    // Implement modal or redirect here
  };

  const handleDelete = (post) => {
    if (window.confirm('Are you sure you want to delete this post?')) {
      axios
        .delete(`/api/community/posts/${post.id}/`)
        .then(() => setPosts((prev) => prev.filter((p) => p.id !== post.id)))
        .catch((err) => alert('Delete failed.'));
    }
  };

  const handleFlag = (post) => {
    axios
      .post(`/api/community/posts/${post.id}/flag/`)
      .then(() => alert('Post flagged for review.'))
      .catch(() => alert('Failed to flag post.'));
  };

  if (!topicId) return <div>Please select a topic to view posts.</div>;

  if (loading) return <div>Loading posts...</div>;

  return (
    <div>
      <h4>Posts</h4>
      {posts.length === 0 ? (
        <div>No posts yet.</div>
      ) : (
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {posts.map((post) => (
            <li key={post.id} style={{ borderBottom: '1px solid #ccc', padding: '1rem 0' }}>
              <ProfileAvatar
                avatar={post.created_by_avatar}
                nickname={post.created_by_nickname}
                username={post.created_by_username}
              />
              <div style={{ marginTop: 4 }}>{post.message}</div>
              <small style={{ color: '#888' }}>
                {new Date(post.created_at).toLocaleString()}
              </small>
              <PostModerationTools
                post={post}
                isModerator={isModerator || post.created_by === currentUser}
                onEdit={() => handleEdit(post)}
                onDelete={() => handleDelete(post)}
                onFlag={() => handleFlag(post)}
              />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default PostList;
