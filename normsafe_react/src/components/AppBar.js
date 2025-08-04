import React from 'react';
import '../styles/AppBar.css';

const AppBar = ({ 
  title = 'NormSafe',
  showNotifications = true,
  showUserMenu = true,
  userInitials = 'OP',
  className = '',
  ...props 
}) => {
  return (
    <header 
      className={`app-bar ${className}`}
      role="banner"
      {...props}
    >
      <div className="app-bar__container">
        <div className="app-bar__left">
          <div className="app-bar__logo">
            <div className="app-bar__logo-icon">
              <div className="app-bar__logo-shapes" aria-hidden="true">
                {/* Logo vectors - simplified representation */}
                <span className="logo-shape logo-shape--1"></span>
                <span className="logo-shape logo-shape--2"></span>
                <span className="logo-shape logo-shape--3"></span>
                <span className="logo-shape logo-shape--4"></span>
              </div>
            </div>
            <h1 className="app-bar__title">{title}</h1>
          </div>
        </div>
        
        <div className="app-bar__right">
          {showNotifications && (
            <button 
              className="app-bar__icon-button"
              aria-label="View notifications"
              type="button"
            >
              <svg 
                className="app-bar__icon" 
                width="24" 
                height="24" 
                viewBox="0 0 24 24"
                fill="currentColor"
                aria-hidden="true"
              >
                <path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"/>
              </svg>
            </button>
          )}
          
          {showUserMenu && (
            <button 
              className="app-bar__user-menu"
              aria-label={`User menu for ${userInitials}`}
              type="button"
            >
              <div className="app-bar__avatar">
                <span className="app-bar__avatar-text">{userInitials}</span>
              </div>
            </button>
          )}
        </div>
      </div>
    </header>
  );
};

AppBar.displayName = 'AppBar';

export default AppBar;