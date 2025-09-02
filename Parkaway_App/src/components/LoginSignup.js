import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/LoginSignup.css';

const LoginSignup = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const navigate = useNavigate();

  const handleLogin = () => {
    // Navigate to main menu
    navigate('/menu');
  };

  const handleSignup = () => {
    // Handle signup logic - for now, just navigate to menu
    navigate('/menu');
  };

  return (
    <div className="login-signup">
      <div className="login-signup__header">
        <div className="login-signup__logo">
          <div className="logo-circle">
            <h1 className="logo-text">PARKAWAY</h1>
          </div>
        </div>
      </div>

      <div className="login-signup__form">
        <h2 className="form-title">SIGN UP</h2>
        
        <div className="form-divider">
          <span className="divider-text">OR</span>
        </div>

        <button 
          className="form-button login-button"
          onClick={handleLogin}
          aria-label="Navigate to login"
        >
          LOGIN
        </button>

        <div className="form-field">
          <label htmlFor="username" className="form-label">
            USERNAME : 
          </label>
          <input
            id="username"
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="form-input"
            aria-required="true"
          />
        </div>

        <div className="password-dots">
          {[...Array(8)].map((_, index) => (
            <div key={index} className="password-dot"></div>
          ))}
        </div>

        <div className="form-field">
          <label htmlFor="password" className="form-label">
            PASSWORD : 
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="form-input"
            aria-required="true"
          />
        </div>

        <div className="form-options">
          <div className="remember-me">
            <input
              id="remember"
              type="checkbox"
              checked={rememberMe}
              onChange={(e) => setRememberMe(e.target.checked)}
              className="checkbox"
            />
            <label htmlFor="remember" className="checkbox-label">
              Remember me
            </label>
          </div>
          
          <button className="forgot-password" aria-label="Forgot password">
            <svg width="50" height="50" viewBox="0 0 50 50" fill="none">
              <path d="M31.25 20.8333V16.6667C31.25 12.0833 27.5833 8.33334 23 8.33334C18.4167 8.33334 14.75 12.0833 14.75 16.6667V20.8333M16.6667 37.5H31.25V25H16.6667V37.5Z" 
                    stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        </div>

        <button 
          className="submit-button"
          onClick={handleSignup}
          aria-label="Submit form"
        >
          <div className="submit-rectangle"></div>
        </button>
      </div>
    </div>
  );
};

export default LoginSignup;