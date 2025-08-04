import React, { useState } from 'react';
import '../styles/ActionMenu.css';

const ActionMenu = ({ 
  isOpen = false,
  onToggle,
  className = '',
  ...props 
}) => {
  const [internalOpen, setInternalOpen] = useState(false);
  
  const isMenuOpen = onToggle ? isOpen : internalOpen;
  const handleToggle = onToggle || (() => setInternalOpen(!internalOpen));

  return (
    <div 
      className={`action-menu ${isMenuOpen ? 'action-menu--open' : ''} ${className}`}
      {...props}
    >
      {/* Help Menu Panel */}
      <div 
        className={`action-menu__panel ${isMenuOpen ? 'action-menu__panel--visible' : ''}`}
        role="menu"
        aria-label="Help menu"
      >
        <div className="action-menu__content">
          <div className="action-menu__items">
            <div className="action-menu__skeleton-item" aria-hidden="true">
              <div className="skeleton-line skeleton-line--short"></div>
            </div>
            <div className="action-menu__skeleton-item" aria-hidden="true">
              <div className="skeleton-line skeleton-line--short"></div>
            </div>
            <div className="action-menu__skeleton-item" aria-hidden="true">
              <div className="skeleton-line skeleton-line--short"></div>
            </div>
            <div className="action-menu__skeleton-item" aria-hidden="true">
              <div className="skeleton-line skeleton-line--medium"></div>
            </div>
          </div>
          
          <div className="action-menu__action">
            <button 
              className="action-menu__help-button"
              type="button"
              role="menuitem"
              aria-label="Get help"
            >
              <svg 
                className="action-menu__help-icon"
                width="16" 
                height="16" 
                viewBox="0 0 16 16"
                fill="currentColor"
                aria-hidden="true"
              >
                <path d="M8 0C3.6 0 0 3.6 0 8s3.6 8 8 8 8-3.6 8-8-3.6-8-8-8zm1 13H7v-2h2v2zm2.1-7.2L10 6.9V7H8V5.5l1.4-1.2c.4-.3.6-.7.6-1.1 0-.8-.7-1.5-1.5-1.5S7 2.4 7 3.2H5.5c0-1.8 1.5-3.2 3.2-3.2s3.2 1.5 3.2 3.2c0 .7-.3 1.4-.8 1.8z"/>
              </svg>
              <span>Help</span>
            </button>
          </div>
        </div>
      </div>

      {/* Floating Action Button */}
      <button 
        className="action-menu__fab"
        onClick={handleToggle}
        aria-label={isMenuOpen ? 'Close help menu' : 'Open help menu'}
        aria-expanded={isMenuOpen}
        aria-haspopup="menu"
        type="button"
      >
        <div className="action-menu__fab-content">
          <div className="action-menu__fab-background">
            <div className="action-menu__fab-gradient"></div>
          </div>
          <svg 
            className={`action-menu__fab-icon ${isMenuOpen ? 'action-menu__fab-icon--close' : ''}`}
            width="24" 
            height="24" 
            viewBox="0 0 24 24"
            fill="currentColor"
            aria-hidden="true"
          >
            {isMenuOpen ? (
              <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
            ) : (
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm5 11h-4v4h-2v-4H7v-2h4V7h2v4h4v2z"/>
            )}
          </svg>
        </div>
      </button>
    </div>
  );
};

ActionMenu.displayName = 'ActionMenu';

export default ActionMenu;