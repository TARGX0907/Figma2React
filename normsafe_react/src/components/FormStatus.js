import React from 'react';
import '../styles/FormStatus.css';

const FormStatus = ({ 
  status = 'incomplete', 
  title = 'Form Status: Incomplete',
  description,
  icon = 'X'
}) => {
  const getStatusClass = () => {
    switch (status) {
      case 'complete':
        return 'form-status--complete';
      case 'in-progress':
        return 'form-status--in-progress';
      case 'incomplete':
      default:
        return 'form-status--incomplete';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'complete':
        return 'Check';
      case 'in-progress':
        return 'Progress';
      case 'incomplete':
      default:
        return icon;
    }
  };

  return (
    <div className={`form-status ${getStatusClass()}`} role="status">
      <div className="form-status__content">
        <div className="form-status__icon" aria-hidden="true">
          {getStatusIcon()}
        </div>
        <div className="form-status__text">
          <div className="form-status__title">{title}</div>
          {description && (
            <div className="form-status__description">{description}</div>
          )}
        </div>
      </div>
    </div>
  );
};

export default FormStatus;