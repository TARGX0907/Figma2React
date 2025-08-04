import React, { useState } from 'react';
import Ellipse from '../components/Ellipse';
import '../styles/LoginPage.css';

const LoginPage = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);

  const handleLogin = (e) => {
    e.preventDefault();
    // This would handle actual login functionality
    console.log('Login with:', { username, password, rememberMe });
  };

  return (
    <div className="login-page">
      <div className="background-image"></div>
      
      {/* Header with logo */}
      <header className="header">
        <div className="logo-container">
          <Ellipse width="303px" height="127px" />
          <h1 className="logo-text">PARKAWAY</h1>
        </div>
      </header>

      <main className="main-content">
        <h2 className="signup-title">SIGN UP</h2>
        
        <div className="separator">
          <span className="or-text">OR</span>
        </div>
        
        <h3 className="login-title">LOGIN</h3>
        
        <form className="login-form" onSubmit={handleLogin}>
          <div className="form-group">
            <label>USERNAME : </label>
            <input 
              type="text" 
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          
          <div className="form-group">
            <label>PASSWORD : </label>
            <input 
              type="password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          
          <div className="password-indicators">
            {Array(10).fill().map((_, index) => (
              <div key={index} className="password-dot"></div>
            ))}
          </div>
          
          <div className="remember-me">
            <input 
              type="checkbox" 
              id="remember-me"
              checked={rememberMe}
              onChange={() => setRememberMe(!rememberMe)}
            />
            <label htmlFor="remember-me">Remember me</label>
          </div>
          
          <button type="submit" className="login-button">
            <span className="arrow-icon">&#8594;</span>
          </button>
        </form>
      </main>
    </div>
  );
};

export default LoginPage;