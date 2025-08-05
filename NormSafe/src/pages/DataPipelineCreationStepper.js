import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import Stepper from '../components/Stepper';
import '../styles/DataPipelineCreationStepper.css';

const DataPipelineCreationStepper = () => {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState(4); // ETL step is active (step 4)
  
  // Auto-transition after 800ms as specified in Figma interaction
  useEffect(() => {
    const timer = setTimeout(() => {
      navigate('/form-builder'); // Navigate to the next frame
    }, 800);

    return () => clearTimeout(timer);
  }, [navigate]);

  // Data pipeline creation steps with their specific states
  const steps = [
    { label: 'Start', status: 'completed' },
    { label: 'Organisation\nDomain', status: 'completed' },
    { label: 'Data', status: 'completed' },
    { label: 'ETL', status: 'active', number: 3 },
    { label: 'Model', status: 'pending', number: 4 },
    { label: 'Version\nControlling', status: 'pending', number: 5 },
    { label: 'Technical', status: 'pending', number: 6 }
  ];

  const breadcrumbItems = [
    { label: 'Dashboard', href: '/dashboard' },
    { label: 'Create', href: '/create' },
    { label: 'Form', href: '/form-creation', active: true }
  ];

  const handleNext = () => {
    if (currentStep < steps.length) {
      setCurrentStep(currentStep + 1);
    }
  };

  const getStepContent = (step) => {
    switch (step) {
      case 1:
        return (
          <div className="step-content">
            <h3>Project Start</h3>
            <p>Initialize your data pipeline project with basic configuration.</p>
          </div>
        );
      case 2:
        return (
          <div className="step-content">
            <h3>Organisation Domain</h3>
            <p>Define the organizational domain and data context for your pipeline.</p>
          </div>
        );
      case 3:
        return (
          <div className="step-content">
            <h3>Data Configuration</h3>
            <p>Specify data sources, formats, and initial data requirements.</p>
          </div>
        );
      case 4:
        return (
          <div className="step-content">
            <h3>ETL Configuration</h3>
            <p>Configure Extract, Transform, and Load processes for your data pipeline.</p>
            <div className="etl-details">
              <div className="etl-section">
                <h4>Extract</h4>
                <p>Define data extraction parameters and source connections.</p>
              </div>
              <div className="etl-section">
                <h4>Transform</h4>
                <p>Set up data transformation rules and processing logic.</p>
              </div>
              <div className="etl-section">
                <h4>Load</h4>
                <p>Configure target destinations and loading strategies.</p>
              </div>
            </div>
          </div>
        );
      case 5:
        return (
          <div className="step-content">
            <h3>Model Configuration</h3>
            <p>Define data models and schema structures for your pipeline.</p>
          </div>
        );
      case 6:
        return (
          <div className="step-content">
            <h3>Version Controlling</h3>
            <p>Set up version control and change management for your pipeline.</p>
          </div>
        );
      case 7:
        return (
          <div className="step-content">
            <h3>Technical Configuration</h3>
            <p>Configure technical parameters and deployment settings.</p>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="data-pipeline-creation-stepper">
      <div className="stepper-container">
        {/* Breadcrumbs */}
        <div className="breadcrumbs-section">
          <Breadcrumbs items={breadcrumbItems} />
        </div>

        {/* Enhanced Stepper for Data Pipeline */}
        <div className="stepper-section">
          <Stepper 
            steps={steps} 
            currentStep={currentStep}
            mode="enhanced"
            variant="data-pipeline"
          />
        </div>

        {/* Step Content */}
        <div className="step-content-section">
          {getStepContent(currentStep)}
        </div>

        {/* Navigation */}
        <div className="stepper-navigation">
          <button 
            className="next-button"
            onClick={handleNext}
            disabled={currentStep >= steps.length}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
};

export default DataPipelineCreationStepper;