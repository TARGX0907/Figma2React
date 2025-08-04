import React from 'react';
import './SuccessCompletionPage.css';
import AppBar from '../components/AppBar';
import ActionMenu from '../components/ActionMenu';
import Button from '../components/Button';
import completionImage from '../assets/images/completion-success.svg';

const SuccessCompletionPage = ({ onNavigate }) => {
  const handleGenerateResults = () => {
    // Handle results generation
    console.log('Generating results...');
    // Navigate to results page or trigger action
    if (onNavigate) {
      onNavigate('results');
    }
  };

  return (
    <div className="success-completion-page">
      <AppBar />
      <ActionMenu />
      
      <main className="success-completion-main">
        <div className="success-completion-container">
          <div className="success-completion-content">
            {/* Success Image */}
            <div className="success-image-container">
              <img 
                src={completionImage} 
                alt="Success completion illustration"
                className="success-image"
              />
            </div>

            {/* Success Message */}
            <div className="success-message">
              <h1 className="success-title">Great going!</h1>
              <p className="success-subtitle">You have completed all steps</p>
            </div>

            {/* Generate Results Button */}
            <div className="success-actions">
              <Button
                variant="contained"
                color="secondary"
                size="large"
                onClick={handleGenerateResults}
                className="generate-results-btn"
              >
                Generate Results
              </Button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default SuccessCompletionPage;