import React, { useEffect, useState } from 'react';
import '../styles/LoadingCompletionPage.css';
import AppBar from '../components/AppBar';
import ActionMenu from '../components/ActionMenu';

const LoadingCompletionPage = ({ onNavigateHome, onNavigateReview, onNavigateStepCompletion, onNavigateSuccessCompletion, onNavigateLoadingCompletion }) => {
  const [progress, setProgress] = useState(85);

  // Auto-transition to success completion page after 5 seconds
  useEffect(() => {
    const progressTimer = setInterval(() => {
      setProgress(prev => {
        if (prev >= 100) {
          clearInterval(progressTimer);
          setTimeout(() => {
            onNavigateSuccessCompletion();
          }, 1000);
          return 100;
        }
        return prev + 3;
      });
    }, 200);

    return () => clearInterval(progressTimer);
  }, [onNavigateSuccessCompletion]);

  return (
    <div className="loading-completion-page">
      <AppBar onNavigateHome={onNavigateHome} />
      
      <div className="loading-completion-content">
        <div className="loading-completion-header">
          <div className="loading-completion-sidebar">
            <div className="loading-nav-items">
              <div className="loading-nav-item">
                <div className="nav-icon dashboard-icon"></div>
                <span>Review Board</span>
              </div>
              <div className="loading-nav-item">
                <div className="nav-icon apps-icon"></div>
                <span>Legal Compliance</span>
              </div>
              <div className="loading-nav-item">
                <div className="nav-icon article-icon"></div>
                <span>Legal Compliance</span>
              </div>
              <div className="loading-nav-item">
                <div className="nav-icon kanban-icon"></div>
                <span>Legal Compliance</span>
              </div>
            </div>
          </div>
          
          <div className="loading-completion-main">
            <div className="loading-completion-status">
              <div className="loading-status-container">
                <div className="loading-icon-wrapper">
                  <div className="loading-spinner"></div>
                </div>
                <div className="loading-text-content">
                  <h3 className="loading-title">Processing Completion</h3>
                  <p className="loading-description">
                    Finalizing your report and generating comprehensive results...
                  </p>
                  <div className="loading-progress">
                    <div className="progress-bar">
                      <div 
                        className="progress-fill" 
                        style={{ width: `${progress}%` }}
                      ></div>
                    </div>
                    <span className="progress-text">{progress}% Complete</span>
                  </div>
                </div>
              </div>
              
              <div className="loading-action-buttons">
                <button 
                  className="loading-button cancel-button"
                  onClick={onNavigateStepCompletion}
                >
                  Cancel Process
                </button>
                <button 
                  className="loading-button continue-button"
                  onClick={onNavigateSuccessCompletion}
                  disabled={progress < 100}
                >
                  {progress >= 100 ? 'Continue' : 'Processing...'}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <ActionMenu />
    </div>
  );
};

export default LoadingCompletionPage;