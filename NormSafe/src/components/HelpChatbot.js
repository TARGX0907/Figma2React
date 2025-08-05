import React from 'react';
import '../styles/HelpChatbot.css';

const HelpIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 17h-2v-2h2v2zm2.07-7.75l-.9.92C13.45 12.9 13 13.5 13 15h-2v-.5c0-1.1.45-2.1 1.17-2.83l1.24-1.26c.37-.36.59-.86.59-1.41 0-1.1-.9-2-2-2s-2 .9-2 2H8c0-2.21 1.79-4 4-4s4 1.79 4 4c0 .88-.36 1.68-.93 2.25z" fill="currentColor"/>
  </svg>
);

const CloseIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
    <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z" fill="currentColor"/>
  </svg>
);

const HelpChatbot = ({ isOpen, onToggle }) => {
  return (
    <>
      {/* Floating Help Button */}
      <button 
        className="help-fab"
        onClick={onToggle}
        aria-label="Open help and chatbot"
        aria-expanded={isOpen}
      >
        <div className="help-fab-icon">
          <HelpIcon />
        </div>
      </button>

      {/* Help Panel */}
      {isOpen && (
        <div className="help-panel" role="dialog" aria-labelledby="help-title">
          <div className="help-panel-content">
            <div className="help-panel-header">
              <h3 id="help-title" className="help-panel-title">Help</h3>
              <button 
                className="help-panel-close"
                onClick={onToggle}
                aria-label="Close help panel"
              >
                <CloseIcon />
              </button>
            </div>
            
            <div className="help-panel-body">
              <div className="help-skeleton">
                <div className="skeleton-line short"></div>
                <div className="skeleton-line medium"></div>
                <div className="skeleton-line long"></div>
                <div className="skeleton-rectangle"></div>
              </div>
              
              <div className="help-actions">
                <button className="help-action-btn primary">
                  Get Started
                </button>
                <button className="help-action-btn secondary">
                  Contact Support
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Overlay */}
      {isOpen && (
        <div 
          className="help-overlay"
          onClick={onToggle}
          aria-hidden="true"
        />
      )}
    </>
  );
};

export default HelpChatbot;