import React from 'react';
import AppBar from '../components/AppBar';
import LoadingSpinner from '../components/LoadingSpinner';
import ActionMenu from '../components/ActionMenu';
import '../styles/LoadingPage.css';

const LoadingPage = ({ 
  loadingText = 'Loading...',
  onComplete,
  className = '',
  ...props 
}) => {
  return (
    <div 
      className={`loading-page ${className}`}
      role="main"
      aria-label="Loading application content"
      {...props}
    >
      {/* App Bar */}
      <AppBar 
        title="NormSafe"
        showNotifications={true}
        showUserMenu={true}
        userInitials="OP"
      />
      
      {/* Main Loading Content */}
      <main className="loading-page__main">
        <div className="loading-page__content">
          <LoadingSpinner 
            size="large"
            className="loading-page__spinner"
          />
        </div>
      </main>
      
      {/* Floating Action Menu */}
      <ActionMenu />
      
      {/* Background overlay for the loading state */}
      <div className="loading-page__overlay" aria-hidden="true"></div>
    </div>
  );
};

LoadingPage.displayName = 'LoadingPage';

export default LoadingPage;