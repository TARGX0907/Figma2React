import React, { useEffect } from 'react';
import AppBar from '../components/AppBar';
import LoadingSpinner from '../components/LoadingSpinner';
import ActionMenu from '../components/ActionMenu';
import '../styles/LoadingPage.css';

const LoadingPage = ({ 
  loadingText = 'Loading...',
  onComplete,
  onNavigateLoadingCompletion,
  className = '',
  ...props 
}) => {
  
  // Auto-transition to loading completion page after 3 seconds
  useEffect(() => {
    const timer = setTimeout(() => {
      if (onNavigateLoadingCompletion) {
        onNavigateLoadingCompletion();
      }
    }, 3000);

    return () => clearTimeout(timer);
  }, [onNavigateLoadingCompletion]);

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