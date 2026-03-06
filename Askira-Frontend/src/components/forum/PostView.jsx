import React, { useEffect, useState } from 'react';
import axios from 'axios';
import ProfileAvatar from './ProfileAvatar';
import NewPost from './NewPost';

const PostView = ({ topic }) => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchPosts = async () => {
    if (!topic) return;
    setLoading(true);
    try {
      const res = await axios.get(`/api/community/topics/${topic.id}/posts/`);
      setPosts(res.data);
    } catch (error) {
      setPosts([]);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchPosts();
    // eslint-disable-next-line
  }, [topic]);

  if (!topic) return <div>Please select a topic to view its posts.</div>;

  return (
    <div>
      <h3>
        {topic.title} {topic.pinned && <span>📌</span>}
      </h3>
      {loading ? (
        <div>Loading posts...</div>
      ) : (
        <ul style={{ padding: 0, listStyle: 'none' }}>
          {posts.length === 0 && <li>No posts yet.</li>}
          {posts.map((post) => (
            <li
              key={post.id}
              style={{
                marginBottom: '1.5rem',
                borderBottom: '1px solid #eee',
                paddingBottom: '1rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center' }}>
                <ProfileAvatar
                  avatar={post.created_by_avatar}
                  nickname={post.created_by_nickname}
                  username={post.created_by_username}
                  size={32}
                />
                <span style={{ marginLeft: 10, color: '#888', fontSize: 12 }}>
                  {new Date(post.created_at).toLocaleString()}
                </span>
              </div>
              <div style={{ marginTop: 8 }}>{post.message}</div>
            </li>
          ))}
        </ul>
      )}
      <NewPost topicId={topic.id} onPostCreated={fetchPosts} />
    </div>
  );
};

export default PostView;