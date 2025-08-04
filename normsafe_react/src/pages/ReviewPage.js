import React from 'react';
import '../styles/ReviewPage.css';

const ReviewPage = ({ 
  className = '',
  ...props 
}) => {
  return (
    <div 
      className={`review-page ${className}`}
      role="main"
      aria-label="User review interface"
      {...props}
    >
      <div className="review-page__container">
        <header className="review-page__header">
          <h1>To Review</h1>
          <span className="review-page__count">1</span>
        </header>
        
        <main className="review-page__content">
          <div className="review-page__card">
            <div className="user-profile">
              <div className="user-profile__avatar">
                <span>M</span>
              </div>
              <div className="user-profile__info">
                <h2>Marcus</h2>
                <p>Developer</p>
                <div className="user-profile__skills">
                  <span className="skill-chip">React</span>
                  <span className="skill-chip">Node.js</span>
                  <span className="skill-chip">TypeScript</span>
                </div>
                <p className="user-profile__bio">
                  Experienced full-stack developer with expertise in modern web technologies.
                </p>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
};

ReviewPage.displayName = 'ReviewPage';

export default ReviewPage;