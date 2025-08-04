import React from 'react';
import './ReviewHeader.css';

const ReviewHeader = ({ title = "To Review", count = 1 }) => {
  return (
    <div className="review-header">
      <h2 className="review-header__title">{title}</h2>
      <div className="review-header__badge">
        <span className="review-header__count">{count}</span>
      </div>
    </div>
  );
};

export default ReviewHeader;