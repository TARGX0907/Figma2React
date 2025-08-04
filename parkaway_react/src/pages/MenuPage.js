import React from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/MenuPage.css';
import menuBackgroundImage from '../assets/images/menu_background_image.svg';

/**
 * MenuPage component for the Parkaway app
 * Displays navigation options for the user
 */
const MenuPage = () => {
  const navigate = useNavigate();

  const handleNavigation = (path) => {
    navigate(path);
  };

  const handleBack = () => {
    navigate(-1);
  };

  return (
    <div className="menu-page">
      <div className="background-image" style={{ backgroundImage: `url(${menuBackgroundImage})` }} />
      
      {/* Status Bar */}
      <div className="status-bar">
        <span className="status-text">wired</span>
        <div className="status-icons">
          <div className="icon circle"></div>
          <div className="icon square"></div>
          <div className="icon triangle"></div>
        </div>
      </div>

      {/* Back Button */}
      <div className="back-section">
        <button 
          className="back-button" 
          onClick={handleBack}
          aria-label="Go back"
        >
          <span className="back-icon">&#x2190;</span>
          <span className="back-text">BACK</span>
        </button>
      </div>

      {/* Navigation Menu */}
      <div className="menu-container">
        <div className="menu-item" onClick={() => handleNavigation('/home')}>
          <div className="menu-icon home-icon"></div>
          <span className="menu-text">HOME</span>
        </div>

        <div className="menu-item" onClick={() => handleNavigation('/map')}>
          <div className="menu-icon map-icon"></div>
          <span className="menu-text">MAPS</span>
        </div>
        
        <div className="menu-item">
          <div className="menu-icon profile-icon"></div>
          <span className="menu-text">PROFILE</span>
        </div>
        
        <div className="menu-item">
          <div className="menu-icon settings-icon"></div>
          <span className="menu-text">SETTINGS</span>
        </div>
        
        <div className="menu-item">
          <div className="menu-icon notifications-icon"></div>
          <span className="menu-text">NOTIFICATIONS</span>
        </div>
      </div>

      {/* Footer */}
      <div className="footer">
        <div className="footer-controls">
          <div className="checkbox-container">
            <input type="checkbox" id="remember-menu" />
            <label htmlFor="remember-menu" className="visually-hidden">Remember selection</label>
          </div>
          
          <div className="home-button">
            <div className="home-icon"></div>
          </div>
          
          <button className="back-icon-button" onClick={handleBack} aria-label="Go back">
            <span className="back-arrow-icon">&#x2190;</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default MenuPage;