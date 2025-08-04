import React from 'react';
import '../styles/Ellipse.css';

const Ellipse = ({ width, height, color, className }) => {
  return (
    <div 
      className={`ellipse ${className || ''}`}
      style={{
        width: width || '100%',
        height: height || '100%',
        backgroundColor: color || 'var(--primary-blue)'
      }}
    />
  );
};

export default Ellipse;