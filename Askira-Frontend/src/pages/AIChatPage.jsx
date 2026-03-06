import React from 'react';
import { Box, Container } from '@mui/material';
import AIChat from '../components/ai-chat/AIChat.jsx';

const AIChatPage = () => {
  return (
    <Box sx={{ 
      display: 'flex',
      flexDirection: 'column',
      minHeight: '100vh',
      backgroundColor: '#f5f5f5'
    }}>
      <Container maxWidth="lg" sx={{ 
        flex: 1,
        py: 3,
        display: 'flex',
        flexDirection: 'column'
      }}>
        <AIChat />
      </Container>
    </Box>
  );
};

export default AIChatPage;
