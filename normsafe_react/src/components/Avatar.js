import React from 'react';
import './Avatar.css';

const Avatar = ({ 
  initials = "M", 
  size = "32px", 
  variant = "circular",
  showBadge = false 
}) => {
  return (
    <div className={`avatar avatar--${size.replace('px', '')} avatar--${variant}`}>
      <span className="avatar__initials">{initials}</span>
      {showBadge && (
        <div className="avatar__badge">
          <div className="badge badge--dot badge--success"></div>
        </div>
      )}
    </div>
  );
};

export default Avatar;