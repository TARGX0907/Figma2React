import React from 'react';
import '../styles/AppBar.css';

const AppBar = ({ title = "NormSafe", children }) => {
  return (
    <header className="app-bar" role="banner">
      <div className="app-bar-container">
        <div className="app-bar-content">
          <div className="app-bar-left">
            <div className="logo-container">
              <div className="logo-icon" aria-hidden="true">
                <svg width="40" height="35" viewBox="0 0 40 35" fill="none">
                  {/* NormSafe logo vectors */}
                  <path d="M7.8144 8.8834H15.6288V16.6978H7.8144V8.8834Z" fill="white"/>
                  <path d="M0 0H7.8144V7.8144H0V0Z" fill="white"/>
                  <path d="M23.443 0H31.2574V7.8144H23.443V0Z" fill="white"/>
                  <path d="M15.6286 0H23.443V7.8144H15.6286V0Z" fill="white"/>
                </svg>
              </div>
              <h1 className="logo-text">{title}</h1>
            </div>
          </div>
          <div className="app-bar-right">
            {children}
          </div>
        </div>
      </div>
    </header>
  );
};

export default AppBar;