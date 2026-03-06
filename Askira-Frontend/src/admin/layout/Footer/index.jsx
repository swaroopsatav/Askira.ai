import React from 'react';
import { Box, Typography, Link, Container, Stack } from '@mui/material';

const Footer = () => {
  return (
    <Box 
      component="footer" 
      sx={{ 
        py: 3, 
        mt: 'auto', 
        backgroundColor: 'background.paper',
        borderTop: (theme) => `1px solid ${theme.palette.divider}`
      }}
    >
      <Container maxWidth="lg">
        <Box
          sx={{
            display: 'flex',
            flexDirection: { xs: 'column', md: 'row' },
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <Typography variant="body2" color="text.secondary" sx={{ mb: { xs: 1, md: 0 } }}>
            © {new Date().getFullYear()} Askira.ai. All rights reserved.
          </Typography>
          
          <Stack direction="row" spacing={2}>
            <Link href="/" color="inherit" underline="hover">
              Home
            </Link>
            <Link href="https://github.com/" target="_blank" rel="noopener" color="inherit" underline="hover">
              Documentation
            </Link>
            <Link href="https://github.com/" target="_blank" rel="noopener" color="inherit" underline="hover">
              Support
            </Link>
          </Stack>
        </Box>
      </Container>
    </Box>
  );
};

export default Footer;
