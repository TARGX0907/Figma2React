import React, { useState } from 'react';
import './App.css';
import LoadingPage from './pages/LoadingPage';
import ReviewPage from './pages/ReviewPage';
import StepCompletionPage from './pages/StepCompletionPage';
import SuccessCompletionPage from './pages/SuccessCompletionPage';
import LoadingCompletionPage from './pages/LoadingCompletionPage';

function App() {
  const [currentPage, setCurrentPage] = useState('loading');

  const handleNavigateHome = () => {
    setCurrentPage('loading');
  };

  const handleNavigateReview = () => {
    setCurrentPage('review');
  };

  const handleNavigateStepCompletion = () => {
    setCurrentPage('step-completion');
  };

  const handleNavigateSuccessCompletion = () => {
    setCurrentPage('success-completion');
  };

  const handleNavigateLoadingCompletion = () => {
    setCurrentPage('loading-completion');
  };

  const renderCurrentPage = () => {
    switch (currentPage) {
      case 'loading':
        return (
          <LoadingPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
      case 'review':
        return (
          <ReviewPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
      case 'step-completion':
        return (
          <StepCompletionPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
      case 'success-completion':
        return (
          <SuccessCompletionPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
      case 'loading-completion':
        return (
          <LoadingCompletionPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
      default:
        return (
          <LoadingPage
            onNavigateHome={handleNavigateHome}
            onNavigateReview={handleNavigateReview}
            onNavigateStepCompletion={handleNavigateStepCompletion}
            onNavigateSuccessCompletion={handleNavigateSuccessCompletion}
            onNavigateLoadingCompletion={handleNavigateLoadingCompletion}
          />
        );
    }
  };

  return (
    <div className="App">
      {renderCurrentPage()}
    </div>
  );
}

export default App;