import React, { useState, useEffect } from 'react';
import ReviewPage from './pages/ReviewPage';
import LoadingPage from './pages/LoadingPage';
import './styles/variables.css';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('loading');

  // Simulate loading process
  useEffect(() => {
    const timer = setTimeout(() => {
      setCurrentPage('review');
    }, 3000); // 3 second loading time

    return () => clearTimeout(timer);
  }, []);

  const handleLoadingComplete = () => {
    setCurrentPage('review');
  };

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'loading':
        return (
          <LoadingPage 
            onComplete={handleLoadingComplete}
            loadingText="Initializing NormSafe..."
          />
        );
      case 'review':
        return <ReviewPage />;
      default:
        return <LoadingPage onComplete={handleLoadingComplete} />;
    }
  };

  return (
    <div className="app" id="main-content">
      {renderCurrentPage()}
    </div>
  );
}

export default App;