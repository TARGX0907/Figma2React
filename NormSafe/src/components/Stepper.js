import React from 'react';
import '../styles/Stepper.css';

const CheckIcon = () => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
    <path d="M16.667 5.83335L7.50004 15L3.33337 10.8334" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

const StepIcon = ({ step, status, number, variant }) => {
  if (status === 'completed' && variant === 'data-pipeline') {
    return (
      <div className="step-icon completed">
        <CheckIcon />
      </div>
    );
  }
  
  if (status === 'completed') {
    return (
      <div className="step-icon completed">
        <CheckIcon />
      </div>
    );
  }
  
  return (
    <div className={`step-icon ${status}`}>
      <span className="step-number">{step.number || number}</span>
    </div>
  );
};

const Stepper = ({ 
  steps = [], 
  currentStep = 0, 
  orientation = 'horizontal',
  extended = false,
  mode = 'standard',
  variant = 'default'
}) => {
  // Handle both array of strings and array of objects
  const processedSteps = steps.map((step, index) => {
    if (typeof step === 'string') {
      return { label: step, id: step.toLowerCase().replace(/\s+/g, '-') };
    }
    return step;
  });

  // Determine step status
  const getStepStatus = (step, index) => {
    if (step.status) {
      return step.status;
    }
    
    if (typeof currentStep === 'string') {
      const currentIndex = processedSteps.findIndex(s => s.id === currentStep);
      if (index < currentIndex) return 'completed';
      if (index === currentIndex) return 'active';
      return 'pending';
    }
    
    if (index < currentStep) return 'completed';
    if (index === currentStep) return 'active';
    return 'pending';
  };

  // Data Pipeline specific rendering - COMPLETELY CUSTOM HORIZONTAL LAYOUT
  if (variant === 'data-pipeline') {
    return (
      <div className="data-pipeline-stepper-wrapper">
        <div className="data-pipeline-stepper-horizontal">
          {processedSteps.map((step, index) => {
            const status = step.status || getStepStatus(step, index);
            
            return (
              <div key={step.id || index} className="data-pipeline-step-container">
                <div className={`data-pipeline-step ${status}`}>
                  <div className={`data-pipeline-step-icon ${status}`}>
                    {status === 'completed' && <CheckIcon />}
                    {status === 'active' && (step.number || (index + 1))}
                    {status === 'pending' && (step.number || (index + 1))}
                  </div>
                  <div className="data-pipeline-step-label">
                    {step.label}
                  </div>
                </div>
                {index < processedSteps.length - 1 && (
                  <div className="data-pipeline-connector" />
                )}
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Standard stepper rendering
  return (
    <div 
      className={`stepper ${orientation} ${extended ? 'extended' : ''} ${mode}`} 
      role="navigation" 
      aria-label="Form progress"
    >
      <div className="stepper-container">
        {processedSteps.map((step, index) => {
          const status = getStepStatus(step, index);
          
          return (
            <div key={step.id || index} className="stepper-step">
              <div className="step-content">
                <StepIcon 
                  step={step} 
                  status={status} 
                  number={index + 1}
                  variant={variant}
                />
                <div className="step-label">
                  <span className={`step-title ${status}`}>
                    {step.label}
                  </span>
                  {extended && step.description && (
                    <span className="step-description">
                      {step.description}
                    </span>
                  )}
                </div>
              </div>
              {index < processedSteps.length - 1 && (
                <div className="step-connector" aria-hidden="true" />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default Stepper;