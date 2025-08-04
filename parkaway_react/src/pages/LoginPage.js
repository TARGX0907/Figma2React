import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Ellipse from '../components/Ellipse';
import '../styles/LoginPage.css';
import backgroundImage from '../assets/images/background_image.svg';

/**
 * LoginPage component for the Parkaway app
 * Allows users to login or navigate to signup
 */
const LoginPage = () => {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleLogin = (e) => {
    e.preventDefault();
    // Login logic would go here
    console.log('Login attempt with:', username, password);
    
    // Navigate to home page after login
    navigate('/home');
  };

  return (
    <div className="login-page">
      <div className="background-image" style={{ backgroundImage: `url(${backgroundImage})` }} />
      
      {/* Status Bar - Just for visual */}
      <div className="status-bar">
        <span className="status-text">wired</span>
        <div className="status-icons">
          <div className="icon circle"></div>
          <div className="icon square"></div>
          <div className="icon triangle"></div>
        </div>
      </div>

      {/* Logo Section */}
      <div className="logo-container">
        <Ellipse className="logo-circle">
          <h1 className="logo-text">PARKAWAY</h1>
        </Ellipse>
      </div>

      {/* Main Content */}
      <div className="content-container">
        <h2 className="title">SIGN UP</h2>
        
        <div className="divider">
          <span className="divider-text">OR</span>
        </div>
        
        <h2 className="login-title">LOGIN</h2>
        
        <form onSubmit={handleLogin}>
          <div className="form-group">
            <label htmlFor="username">USERNAME : </label>
            <input 
              type="text" 
              id="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              aria-label="Username"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">PASSWORD : </label>
            <input 
              type={showPassword ? "text" : "password"} 
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              aria-label="Password"
            />
            <div className="password-dots">
              {Array(10).fill().map((_, index) => (
                <div key={index} className="dot"></div>
              ))}
            </div>
          </div>
          
          <div className="form-actions">
            <div className="checkbox-container">
              <input type="checkbox" id="remember" />
              <label htmlFor="remember">Remember me</label>
            </div>
            
            <button type="button" className="forgot-password">
              <i className="icon-key"></i>
            </button>
          </div>
          
          <button type="submit" className="login-button">Login</button>
        </form>
      </div>
    </div>
  );
};

export default LoginPage;