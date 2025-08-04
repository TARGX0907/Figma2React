import React from 'react';
import '../styles/NavigationCard.css';

const NavigationCard = ({ 
  title = 'Navigation',
  items = [],
  onItemClick
}) => {
  return (
    <div className="navigation-card">
      <div className="navigation-card__header">
        <h3 className="navigation-card__title">{title}</h3>
      </div>
      <nav className="navigation-card__nav" role="navigation">
        <ul className="navigation-card__list">
          {items.map((item, index) => (
            <li key={index} className="navigation-card__item">
              <button
                className={`navigation-card__link ${item.active ? 'navigation-card__link--active' : ''}`}
                onClick={() => onItemClick && onItemClick(item, index)}
                disabled={item.disabled}
                aria-current={item.active ? 'page' : undefined}
              >
                {item.icon && (
                  <span className="navigation-card__icon" aria-hidden="true">
                    {item.icon}
                  </span>
                )}
                <span className="navigation-card__label">{item.label}</span>
                {item.badge && (
                  <span className="navigation-card__badge" aria-label={`${item.badge} items`}>
                    {item.badge}
                  </span>
                )}
              </button>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
};

export default NavigationCard;