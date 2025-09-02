import React from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/MainMenu.css';

const MainMenu = () => {
  const navigate = useNavigate();

  const handleBackClick = () => {
    navigate('/');
  };

  const handleHomeClick = () => {
    navigate('/home');
  };

  const handleProfileClick = () => {
    // Navigate to profile page when implemented
    console.log('Profile clicked');
  };

  const handleSettingsClick = () => {
    // Navigate to settings page when implemented
    console.log('Settings clicked');
  };

  const handleNotificationsClick = () => {
    // Navigate to notifications page when implemented
    console.log('Notifications clicked');
  };

  return (
    <div className="main-menu">
      <div className="main-menu__content">
        <div className="main-menu__header">
          <button 
            className="back-button"
            onClick={handleBackClick}
            aria-label="Go back"
          >
            <svg width="50" height="50" viewBox="0 0 50 50" fill="none">
              <path d="M31.25 19.7917L19.7917 25L31.25 30.2083" 
                    stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            <span className="back-text">BACK</span>
          </button>
        </div>

        <div className="menu-options">
          <div className="menu-item">
            <button 
              className="menu-button"
              onClick={handleHomeClick}
              aria-label="Go to home"
            >
              <div className="menu-icon home-icon">
                <svg width="40" height="40" viewBox="0 0 40 40" fill="none">
                  <path d="M20 8L32 18V32H25V22H15V32H8V18L20 8Z" fill="currentColor"/>
                  <circle cx="20" cy="16" r="2" fill="currentColor"/>
                </svg>
              </div>
              <span className="menu-text">HOME</span>
            </button>
          </div>

          <div className="menu-item">
            <button 
              className="menu-button"
              onClick={handleProfileClick}
              aria-label="Go to profile"
            >
              <div className="menu-icon profile-icon">
                <svg width="50" height="50" viewBox="0 0 50 50" fill="none">
                  <path d="M25 8C28.5 8 31.25 10.75 31.25 14.25S28.5 20.5 25 20.5S18.75 17.75 18.75 14.25S21.5 8 25 8ZM25 35C31.25 35 37.5 38.25 37.5 42H12.5C12.5 38.25 18.75 35 25 35Z" 
                        fill="currentColor"/>
                </svg>
              </div>
              <span className="menu-text">PROFILE</span>
            </button>
          </div>

          <div className="menu-item">
            <button 
              className="menu-button"
              onClick={handleSettingsClick}
              aria-label="Go to settings"
            >
              <div className="menu-icon settings-icon">
                <svg width="40" height="40" viewBox="0 0 40 40" fill="none">
                  <path d="M20 13C16.134 13 13 16.134 13 20S16.134 27 20 27S27 23.866 27 20S23.866 13 20 13ZM35.82 17.74L32.46 15.42C32.6 14.63 32.67 13.82 32.67 13S32.6 11.37 32.46 10.58L35.82 8.26C36.12 8.06 36.19 7.65 36.01 7.35L33.01 2.65C32.83 2.35 32.42 2.28 32.12 2.48L28.3 4.91C27.56 4.37 26.76 3.93 25.9 3.61L25.4 -0.5C25.37 -0.82 25.09 -1 24.8 -1H18.8C18.51 -1 18.23 -0.82 18.2 -0.5L17.7 3.61C16.84 3.93 16.04 4.37 15.3 4.91L11.48 2.48C11.18 2.28 10.77 2.35 10.59 2.65L7.59 7.35C7.41 7.65 7.48 8.06 7.78 8.26L11.14 10.58C11 11.37 10.93 12.18 10.93 13S11 14.63 11.14 15.42L7.78 17.74C7.48 17.94 7.41 18.35 7.59 18.65L10.59 23.35C10.77 23.65 11.18 23.72 11.48 23.52L15.3 21.09C16.04 21.63 16.84 22.07 17.7 22.39L18.2 26.5C18.23 26.82 18.51 27 18.8 27H24.8C25.09 27 25.37 26.82 25.4 26.5L25.9 22.39C26.76 22.07 27.56 21.63 28.3 21.09L32.12 23.52C32.42 23.72 32.83 23.65 33.01 23.35L36.01 18.65C36.19 18.35 36.12 17.94 35.82 17.74Z" 
                        fill="currentColor"/>
                </svg>
              </div>
              <span className="menu-text">SETTINGS</span>
            </button>
          </div>

          <div className="menu-item">
            <button 
              className="menu-button"
              onClick={handleNotificationsClick}
              aria-label="Go to notifications"
            >
              <div className="menu-icon notifications-icon">
                <svg width="50" height="50" viewBox="0 0 50 50" fill="none">
                  <path d="M25 8.33334C22.9167 8.33334 21.25 10 21.25 12.0833V14.5833C17.875 16.125 15.625 19.5833 15.625 23.5417V31.25L12.5 34.375V37.5H37.5V34.375L34.375 31.25V23.5417C34.375 19.5833 32.125 16.125 28.75 14.5833V12.0833C28.75 10 27.0833 8.33334 25 8.33334ZM25 45.8333C27.0833 45.8333 28.75 44.1667 28.75 42.0833H21.25C21.25 44.1667 22.9167 45.8333 25 45.8333Z" 
                        fill="currentColor"/>
                </svg>
              </div>
              <span className="menu-text">NOTIFICATIONS</span>
            </button>
          </div>
        </div>

        <div className="menu-footer">
          <div className="footer-options">
            <input
              type="checkbox"
              id="remember-menu"
              className="footer-checkbox"
            />
            <label htmlFor="remember-menu" className="checkbox-label">
              Remember preferences
            </label>
            
            <button className="forgot-button" aria-label="Additional options">
              <svg width="50" height="50" viewBox="0 0 50 50" fill="none">
                <path d="M31.25 20.8333V16.6667C31.25 12.0833 27.5833 8.33334 23 8.33334C18.4167 8.33334 14.75 12.0833 14.75 16.6667V20.8333M16.6667 37.5H31.25V25H16.6667V37.5Z" 
                      stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
          
          <div className="submit-area">
            <div className="submit-rectangle"></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MainMenu;