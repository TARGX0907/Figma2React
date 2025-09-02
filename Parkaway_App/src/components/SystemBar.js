import React from 'react';
import '../styles/SystemBar.css';

const SystemBar = () => {
  return (
    <div className="system-bar">
      <div className="system-bar__content">
        <span className="system-bar__text">wired</span>
        <div className="system-bar__controls">
          <div className="system-bar__control circle"></div>
          <div className="system-bar__control square"></div>
          <div className="system-bar__control triangle"></div>
        </div>
      </div>
    </div>
  );
};

export default SystemBar;