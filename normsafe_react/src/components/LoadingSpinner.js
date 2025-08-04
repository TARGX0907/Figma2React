import React from 'react';
import '../styles/LoadingSpinner.css';

const LoadingSpinner = ({ 
  size = 'large',
  className = '',
  ...props 
}) => {
  return (
    <div 
      className={`loading-spinner loading-spinner--${size} ${className}`}
      role="status"
      aria-label="Loading content"
      {...props}
    >
      <div className="loading-spinner__shapes">
        <img 
          src={`${process.env.PUBLIC_URL}/images/loading-shapes.svg`}
          alt="" 
          className="loading-spinner__image"
          aria-hidden="true"
        />
      </div>
      <p className="loading-spinner__text">Loading...</p>
    </div>
  );
};

LoadingSpinner.displayName = 'LoadingSpinner';

export default LoadingSpinner;