import React from 'react';

const ProfileAvatar = ({ avatar, nickname, username, size = 40 }) => (
  <span style={{ display: 'inline-flex', alignItems: 'center' }}>
    {avatar ? (
      <img
        src={avatar}
        alt="avatar"
        width={size}
        height={size}
        style={{ borderRadius: '50%', objectFit: 'cover', marginRight: 8 }}
      />
    ) : (
      <span
        style={{
          display: 'inline-block',
          width: size,
          height: size,
          borderRadius: '50%',
          background: '#bbb',
          textAlign: 'center',
          lineHeight: `${size}px`,
          color: '#fff',
          fontWeight: 'bold',
          marginRight: 8,
        }}
      >
        {(nickname || username || '?')[0].toUpperCase()}
      </span>
    )}
    <span>{nickname || username}</span>
  </span>
);

export default ProfileAvatar;