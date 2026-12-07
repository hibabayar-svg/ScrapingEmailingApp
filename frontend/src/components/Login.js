import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { GoogleLogin, GoogleOAuthProvider } from '@react-oauth/google';
import '../styles/Login.css';
import loadingIcon from '../assets/loading.svg';

// Login component handles user authentication via email/password and Google OAuth
function Login({ setUser }) {
  // State for form inputs and UI control
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isRegister, setIsRegister] = useState(false); // Toggle between login/register
  const [error, setError] = useState(''); // Display error messages
  const [loading, setLoading] = useState(false); // Control loading spinner
  const navigate = useNavigate();

  // Log Google Client ID for debugging
  console.log('Google Client ID:', process.env.REACT_APP_GOOGLE_CLIENT_ID);

  // Handle email/password form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email || !password) {
      setError('Email and password are required');
      return;
    }
    setLoading(true);
    setError('');
    
    try {
      const endpoint = isRegister ? '/register' : '/login';
      const response = await axios.post(`http://localhost:5000/api${endpoint}`, {
        email,
        password
      });
      
      setUser(response.data.user); // Update user state
      localStorage.setItem('token', response.data.token); // Store JWT token
      navigate('/scraper'); // Redirect to scraper page
    } catch (err) {
      setError(err.response?.data?.error || 'An error occurred during authentication');
    } finally {
      setLoading(false);
    }
  };

  // Handle successful Google login
  const handleGoogleSuccess = async (credentialResponse) => {
    if (!credentialResponse.credential) {
      setError('Google authentication failed: No credential received');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const response = await axios.post('http://localhost:5000/api/google-login', {
        token: credentialResponse.credential
      });
      
      setUser(response.data.user);
      localStorage.setItem('token', response.data.token);
      navigate('/scraper');
    } catch (err) {
      console.error('Google login error:', err);
      setError(err.response?.data?.error || 'Google login failed');
    } finally {
      setLoading(false);
    }
  };

  // Handle Google login errors
  const handleGoogleError = () => {
    setError('Google login failed');
  };

  return (
    // GoogleOAuthProvider wraps the component to enable Google login
    // Loads Google Client ID from frontend/.env (REACT_APP_GOOGLE_CLIENT_ID)
    <GoogleOAuthProvider clientId={process.env.REACT_APP_GOOGLE_CLIENT_ID || ''}>
      <div className="login-container">
        <div className="login-card">
          <h2>{isRegister ? 'Register' : 'Login'}</h2>
          <form onSubmit={handleSubmit}>
            <input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <button type="submit" disabled={loading}>
              {loading ? <img src={loadingIcon} alt="Loading" className="loading-icon" /> : (isRegister ? 'Register' : 'Login')}
            </button>
          </form>
          <div className="google-login">
            <GoogleLogin
              onSuccess={handleGoogleSuccess}
              onError={handleGoogleError}
              text={isRegister ? 'signup_with' : 'signin_with'}
              shape="rectangular"
              theme="filled_blue"
            />
          </div>
          {error && <p className="error">{error}</p>}
          <p>
            {isRegister ? 'Already have an account?' : 'No account?'}
            <span onClick={() => setIsRegister(!isRegister)}>
              {isRegister ? ' Login' : ' Register'}
            </span>
          </p>
        </div>
      </div>
    </GoogleOAuthProvider>
  );
}

export default Login;