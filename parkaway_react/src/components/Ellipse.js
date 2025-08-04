import React from 'react';
import '../styles/Ellipse.css';

/**
 * Ellipse component used for the logo circle in the Parkaway app
 * @param {Object} props - Component props
 * @param {string} props.className - Additional CSS classes
 * @param {Object} props.style - Additional inline styles
 * @param {React.ReactNode} props.children - Child elements to render inside the ellipse
 */
const Ellipse = ({ className, style, children }) => {
  return (
    <div 
      className={`ellipse ${className || ''}`} 
      style={style}
    >
      {children}
    </div>
  );
};

export default Ellipse;