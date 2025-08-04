import React from 'react';
import '../styles/Breadcrumb.css';

const Breadcrumb = ({ items = [] }) => {
  return (
    <nav className="breadcrumb" role="navigation" aria-label="Breadcrumb">
      <ol className="breadcrumb__list">
        {items.map((item, index) => (
          <li 
            key={index} 
            className={`breadcrumb__item ${item.current ? 'breadcrumb__item--current' : ''}`}
          >
            {item.href && !item.current ? (
              <a 
                href={item.href} 
                className="breadcrumb__link"
                aria-current={item.current ? 'page' : undefined}
              >
                {item.icon && <span className="breadcrumb__icon">{item.icon}</span>}
                {item.label}
              </a>
            ) : (
              <span className="breadcrumb__text">
                {item.icon && <span className="breadcrumb__icon">{item.icon}</span>}
                {item.label}
              </span>
            )}
            {index < items.length - 1 && (
              <span className="breadcrumb__separator" aria-hidden="true">/</span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
};

export default Breadcrumb;