import React from 'react';
import { Box, CircularProgress, Typography } from '@mui/material';

const LoadingComponent = ({ size = 'medium', message = 'Loading...', fullScreen = false }) => {
  const sizes = {
    small: 24,
    medium: 40,
    large: 60,
  };

  const content = (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 2,
        p: 3,
      }}
    >
      <CircularProgress size={sizes[size] || sizes.medium} />
      {message && (
        <Typography variant="body1" color="text.secondary">
          {message}
        </Typography>
      )}
    </Box>
  );

  if (fullScreen) {
    return (
      <Box
        sx={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: 'background.paper',
          zIndex: 1400,
        }}
      >
        {content}
      </Box>
    );
  }

  return content;
};

export default LoadingComponent;
