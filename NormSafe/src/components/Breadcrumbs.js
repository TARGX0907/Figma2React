import React from 'react';
import '../styles/Breadcrumbs.css';

const ChevronRightIcon = () => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
    <path d="M7.42496 15L12.425 10L7.42496 5" fill="currentColor" />
  </svg>
);

const Breadcrumbs = ({ items = [] }) => {
  return (
    <nav className="breadcrumbs" aria-label="breadcrumb">
      <ol className="breadcrumbs-list">
        {items.map((item, index) => (
          <li key={index} className="breadcrumbs-item">
            <div className="breadcrumbs-link">
              {item.icon && (
                <span className="breadcrumbs-icon" aria-hidden="true">
                  {item.icon}
                </span>
              )}
              <span className={`breadcrumbs-text ${item.current ? 'current' : ''}`}>
                {item.label}
              </span>
            </div>
            {index < items.length - 1 && (
              <div className="breadcrumbs-separator" aria-hidden="true">
                <ChevronRightIcon />
              </div>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
};

export default Breadcrumbs;