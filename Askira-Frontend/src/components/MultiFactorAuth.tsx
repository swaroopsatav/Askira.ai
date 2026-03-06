import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface MFAStatus {
  mfa_enabled: boolean;
  mfa_method: string | null;
  has_backup_codes: boolean;
}

interface MFAEnableResponse {
  secret?: string;
  verification_code?: string;
}

interface MFAVerifyResponse {
  mfa_enabled: boolean;
  mfa_method: string;
  backup_codes?: string[];
}

interface MFABackupCodesResponse {
  backup_codes: string[];
}

const MultiFactorAuth: React.FC = () => {
  // State variables
  const [status, setStatus] = useState<MFAStatus>({
    mfa_enabled: false,
    mfa_method: null,
    has_backup_codes: false,
  });
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedMethod, setSelectedMethod] = useState<string>('totp');
  const [secret, setSecret] = useState<string | null>(null);
  const [verificationCode, setVerificationCode] = useState<string>('');
  const [emailCode, setEmailCode] = useState<string>('');
  const [password, setPassword] = useState<string>('');
  const [backupCodes, setBackupCodes] = useState<string[]>([]);
  const [showBackupCodes, setShowBackupCodes] = useState<boolean>(false);

  // Fetch MFA status on component mount
  useEffect(() => {
    fetchMFAStatus();
  }, []);

  // Fetch MFA status from the API
  const fetchMFAStatus = async () => {
    try {
      setLoading(true);
      const response = await axios.get('/api/mfa/status/');
      setStatus(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch MFA status');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Enable MFA
  const handleEnableMFA = async () => {
    try {
      setLoading(true);
      const response = await axios.post<MFAEnableResponse>('/api/mfa/enable/', {
        mfa_method: selectedMethod,
      });

      if (selectedMethod === 'totp') {
        setSecret(response.data.secret);
      } else if (selectedMethod === 'email') {
        // Email verification code has been sent
        alert('A verification code has been sent to your email');
      }

      setError(null);
    } catch (err) {
      setError('Failed to enable MFA');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Verify MFA setup
  const handleVerifyMFA = async () => {
    try {
      setLoading(true);
      const response = await axios.post<MFAVerifyResponse>('/api/mfa/verify/', {
        code: selectedMethod === 'totp' ? verificationCode : emailCode,
      });

      if (response.data.mfa_enabled) {
        if (response.data.backup_codes) {
          setBackupCodes(response.data.backup_codes);
          setShowBackupCodes(true);
        }
        await fetchMFAStatus();
      }

      setError(null);
    } catch (err) {
      setError('Failed to verify MFA code');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Disable MFA
  const handleDisableMFA = async () => {
    try {
      setLoading(true);
      await axios.post('/api/mfa/disable/', {
        password,
      });

      setPassword('');
      await fetchMFAStatus();
      setError(null);
    } catch (err) {
      setError('Failed to disable MFA');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Generate new backup codes
  const handleGenerateBackupCodes = async () => {
    try {
      setLoading(true);
      const response = await axios.post<MFABackupCodesResponse>('/api/mfa/backup-codes/', {
        password,
      });

      setBackupCodes(response.data.backup_codes);
      setShowBackupCodes(true);
      setPassword('');
      setError(null);
    } catch (err) {
      setError('Failed to generate backup codes');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Render QR code image for TOTP setup
  const renderQRCode = () => {
    if (!secret) return null;

    return (
      <div className="qr-code-container">
        <h3>Scan this QR code with your authenticator app</h3>
        <img 
          src={`/api/mfa/qrcode/`} 
          alt="QR Code for authenticator app" 
          className="qr-code-image"
        />
        <p>Or enter this code manually: <strong>{secret}</strong></p>
      </div>
    );
  };

  // Render backup codes
  const renderBackupCodes = () => {
    if (!showBackupCodes || backupCodes.length === 0) return null;

    return (
      <div className="backup-codes-container">
        <h3>Backup Codes</h3>
        <p>Save these backup codes in a secure location. Each code can only be used once.</p>
        <div className="backup-codes-grid">
          {backupCodes.map((code, index) => (
            <div key={index} className="backup-code">
              {code}
            </div>
          ))}
        </div>
        <button 
          onClick={() => setShowBackupCodes(false)}
          className="btn btn-secondary mt-3"
        >
          Hide Backup Codes
        </button>
      </div>
    );
  };

  if (loading && !status.mfa_enabled) {
    return <div>Loading...</div>;
  }

  return (
    <div className="mfa-container">
      <h2>Multi-Factor Authentication</h2>

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {status.mfa_enabled ? (
        <div className="mfa-enabled-section">
          <div className="alert alert-success" role="alert">
            MFA is enabled using {status.mfa_method} method
          </div>

          {status.has_backup_codes ? (
            <div className="backup-codes-section">
              <h3>Backup Codes</h3>
              <p>You have backup codes available.</p>
              <button 
                onClick={() => setShowBackupCodes(true)}
                className="btn btn-secondary"
                disabled={showBackupCodes}
              >
                View Backup Codes
              </button>

              <div className="mt-3">
                <h4>Generate New Backup Codes</h4>
                <p>This will invalidate your existing backup codes.</p>
                <div className="form-group">
                  <label htmlFor="password">Password</label>
                  <input
                    type="password"
                    className="form-control"
                    id="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                  />
                </div>
                <button 
                  onClick={handleGenerateBackupCodes}
                  className="btn btn-warning mt-2"
                  disabled={!password}
                >
                  Generate New Backup Codes
                </button>
              </div>
            </div>
          ) : (
            <div className="alert alert-warning" role="alert">
              You don't have backup codes. It's recommended to generate them.
            </div>
          )}

          <div className="disable-mfa-section mt-4">
            <h3>Disable MFA</h3>
            <div className="form-group">
              <label htmlFor="disable-password">Password</label>
              <input
                type="password"
                className="form-control"
                id="disable-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
              />
            </div>
            <button 
              onClick={handleDisableMFA}
              className="btn btn-danger mt-2"
              disabled={!password}
            >
              Disable MFA
            </button>
          </div>
        </div>
      ) : (
        <div className="mfa-setup-section">
          <p>Enhance your account security by enabling Multi-Factor Authentication.</p>

          <div className="form-group">
            <label htmlFor="mfa-method">Select MFA Method</label>
            <select
              className="form-control"
              id="mfa-method"
              value={selectedMethod}
              onChange={(e) => setSelectedMethod(e.target.value)}
            >
              <option value="totp">Authenticator App (TOTP)</option>
              <option value="email">Email</option>
            </select>
          </div>

          {!secret ? (
            <button 
              onClick={handleEnableMFA}
              className="btn btn-primary mt-2"
            >
              Set Up MFA
            </button>
          ) : (
            <div className="verification-section mt-3">
              {renderQRCode()}

              <div className="form-group mt-3">
                <label htmlFor="verification-code">Verification Code</label>
                <input
                  type="text"
                  className="form-control"
                  id="verification-code"
                  value={verificationCode}
                  onChange={(e) => setVerificationCode(e.target.value)}
                  placeholder="Enter the 6-digit code"
                  maxLength={6}
                />
              </div>

              <button 
                onClick={handleVerifyMFA}
                className="btn btn-success mt-2"
                disabled={verificationCode.length !== 6}
              >
                Verify and Enable
              </button>
            </div>
          )}

          {selectedMethod === 'email' && (
            <div className="email-verification-section mt-3">
              <div className="form-group">
                <label htmlFor="email-code">Email Verification Code</label>
                <input
                  type="text"
                  className="form-control"
                  id="email-code"
                  value={emailCode}
                  onChange={(e) => setEmailCode(e.target.value)}
                  placeholder="Enter the code sent to your email"
                />
              </div>

              <button 
                onClick={handleVerifyMFA}
                className="btn btn-success mt-2"
                disabled={!emailCode}
              >
                Verify and Enable
              </button>
            </div>
          )}
        </div>
      )}

      {renderBackupCodes()}
    </div>
  );
};

export default MultiFactorAuth;
