import React, { useState } from 'react';
import { Box, Typography, TextField, Button, Paper, Container } from '@mui/material';
import { useAuth } from '../../contexts/AuthContext';

const MultiFactorAuth = () => {
  const [code, setCode] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const { verifyMfaCode } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    
    if (!code) {
      setError('Please enter the verification code');
      return;
    }

    try {
      setIsLoading(true);
      await verifyMfaCode(code);
      setSuccess('Verification successful! Redirecting...');
      // Redirect or update UI as needed
    } catch (err) {
      setError(err.message || 'Failed to verify code');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResendCode = async () => {
    try {
      setError('');
      setSuccess('');
      // Implement resend code logic here
      setSuccess('A new verification code has been sent to your email');
    } catch (err) {
      setError(err.message || 'Failed to resend code');
    }
  };

  return (
    <Container component="main" maxWidth="xs">
      <Paper elevation={3} sx={{ p: 4, mt: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <Typography component="h1" variant="h5" gutterBottom>
          Two-Factor Authentication
        </Typography>
        
        <Typography variant="body2" color="text.secondary" align="center" sx={{ mb: 3 }}>
          We've sent a verification code to your registered email. Please enter it below to continue.
        </Typography>

        {error && (
          <Typography color="error" sx={{ mb: 2 }}>
            {error}
          </Typography>
        )}
        
        {success && (
          <Typography color="success.main" sx={{ mb: 2 }}>
            {success}
          </Typography>
        )}

        <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1, width: '100%' }}>
          <TextField
            margin="normal"
            required
            fullWidth
            id="code"
            label="Verification Code"
            name="code"
            autoComplete="one-time-code"
            autoFocus
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
          
          <Button
            type="submit"
            fullWidth
            variant="contained"
            disabled={isLoading}
            sx={{ mt: 3, mb: 2 }}
          >
            {isLoading ? 'Verifying...' : 'Verify Code'}
          </Button>
          
          <Button
            fullWidth
            variant="text"
            onClick={handleResendCode}
            disabled={isLoading}
            sx={{ textTransform: 'none' }}
          >
            Resend Code
          </Button>
        </Box>
      </Paper>
    </Container>
  );
};

export default MultiFactorAuth;
