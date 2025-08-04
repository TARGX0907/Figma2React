import React from 'react';
import './Chip.css';

const Chip = ({ 
  label = "Chip", 
  size = "medium", 
  color = "default", 
  variant = "filled",
  onDelete = null 
}) => {
  return (
    <div className={`chip chip--${size} chip--${color} chip--${variant}`}>
      <span className="chip__label">{label}</span>
      {onDelete && (
        <button className="chip__delete" onClick={onDelete} aria-label="Delete">
          ×
        </button>
      )}
    </div>
  );
};

export default Chip;