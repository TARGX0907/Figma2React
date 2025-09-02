import React, { useState } from 'react';
import SignUpModal from './components/SignUpModal';
import './App.css';

function App() {
  const [isSignUpModalOpen, setIsSignUpModalOpen] = useState(true);

  const handleCloseSignUpModal = () => {
    setIsSignUpModalOpen(false);
  };

  const handleSignInClick = () => {
    console.log('Navigate to sign in');
    // TODO: Implement navigation to sign in page/modal
    setIsSignUpModalOpen(false);
  };

  const handleOpenSignUpModal = () => {
    setIsSignUpModalOpen(true);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>React App with Figma Sign Up</h1>
        
        {!isSignUpModalOpen && (
          <button 
            onClick={handleOpenSignUpModal}
            className="open-modal-button"
          >
            Open Sign Up Modal
          </button>
        )}
        
        <SignUpModal 
          isOpen={isSignUpModalOpen}
          onClose={handleCloseSignUpModal}
          onSignInClick={handleSignInClick}
        />
      </header>
    </div>
  );
}

export default App;