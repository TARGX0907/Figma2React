import React from 'react';
import './Card.css';

const Card = ({ children, elevation = 1, className = '' }) => {
  return (
    <div className={`card card--elevation-${elevation} ${className}`}>
      {children}
    </div>
  );
};

const CardHeader = ({ avatar, title, subheader, action }) => {
  return (
    <div className="card__header">
      {avatar && <div className="card__header-avatar">{avatar}</div>}
      <div className="card__header-content">
        {title && <div className="card__header-title">{title}</div>}
        {subheader && <div className="card__header-subheader">{subheader}</div>}
      </div>
      {action && <div className="card__header-action">{action}</div>}
    </div>
  );
};

const CardContent = ({ children, className = '' }) => {
  return (
    <div className={`card__content ${className}`}>
      {children}
    </div>
  );
};

const CardActions = ({ children, className = '' }) => {
  return (
    <div className={`card__actions ${className}`}>
      {children}
    </div>
  );
};

Card.Header = CardHeader;
Card.Content = CardContent;
Card.Actions = CardActions;

export default Card;