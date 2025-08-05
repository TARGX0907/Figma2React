import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Breadcrumbs from '../components/Breadcrumbs';
import Stepper from '../components/Stepper';
import '../styles/FormCreationStepper.css';

const FormCreationStepper = () => {
  const [currentStep, setCurrentStep] = useState(2); // Current step is "Data" (0-indexed)
  const navigate = useNavigate();

  const breadcrumbItems = [
    { label: 'Dashboard', href: '/dashboard', isActive: false },
    { label: 'Create', href: '/create', isActive: false },
    { label: 'Form', href: '/form-creation', isActive: true }
  ];

  const stepperData = [
    {
      label: 'Start',
      status: 'completed',
      description: 'Project initialization'
    },
    {
      label: 'Organisation Domain',
      status: 'completed',
      description: 'Configure domain settings'
    },
    {
      label: 'Data',
      status: 'current',
      description: 'Set up data sources'
    },
    {
      label: 'ETL',
      status: 'pending',
      description: 'Extract, Transform, Load'
    },
    {
      label: 'Model',
      status: 'pending',
      description: 'Define data models'
    },
    {
      label: 'Version Controlling',
      status: 'pending',
      description: 'Version management setup'
    },
    {
      label: 'Technical',
      status: 'pending',
      description: 'Technical configuration'
    }
  ];

  // Auto-transition to next frame after 800ms (matching Figma interaction)
  useEffect(() => {
    const timer = setTimeout(() => {
      // This would navigate to Frame 81 in the actual implementation
      console.log('Auto-transitioning to next frame...');
      // navigate('/frame-81'); // Uncomment when Frame 81 is implemented
    }, 800);

    return () => clearTimeout(timer);
  }, [navigate]);

  const handleStepClick = (stepIndex) => {
    // Only allow navigation to completed steps or the current step
    if (stepIndex <= currentStep) {
      setCurrentStep(stepIndex);
    }
  };

  const handleNext = () => {
    if (currentStep < stepperData.length - 1) {
      setCurrentStep(currentStep + 1);
    } else {
      // Navigate to next frame when reaching the end
      console.log('Navigating to next frame...');
      // navigate('/frame-81'); // Uncomment when Frame 81 is implemented
    }
  };

  const renderStepContent = () => {
    const currentStepData = stepperData[currentStep];
    
    switch (currentStep) {
      case 0:
        return (
          <div className="step-content">
            <h2>Project Start</h2>
            <p>Welcome to the form creation wizard. Let's get started with your new project.</p>
          </div>
        );
      case 1:
        return (
          <div className="step-content">
            <h2>Organisation Domain</h2>
            <p>Configure your organisation domain settings and preferences.</p>
          </div>
        );
      case 2:
        return (
          <div className="step-content">
            <h2>Data Configuration</h2>
            <p>Set up your data sources and configure data connections.</p>
            <div className="data-config-form">
              <div className="form-group">
                <label htmlFor="dataSource">Data Source Type</label>
                <select id="dataSource" name="dataSource">
                  <option value="">Select data source</option>
                  <option value="database">Database</option>
                  <option value="api">API</option>
                  <option value="file">File Upload</option>
                  <option value="cloud">Cloud Storage</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="connectionString">Connection String</label>
                <input
                  type="text"
                  id="connectionString"
                  name="connectionString"
                  placeholder="Enter connection details"
                />
              </div>
            </div>
          </div>
        );
      case 3:
        return (
          <div className="step-content">
            <h2>ETL Process</h2>
            <p>Configure Extract, Transform, and Load processes for your data.</p>
          </div>
        );
      case 4:
        return (
          <div className="step-content">
            <h2>Data Model</h2>
            <p>Define your data models and relationships.</p>
          </div>
        );
      case 5:
        return (
          <div className="step-content">
            <h2>Version Controlling</h2>
            <p>Set up version management and collaboration features.</p>
          </div>
        );
      case 6:
        return (
          <div className="step-content">
            <h2>Technical Configuration</h2>
            <p>Configure technical settings and deployment options.</p>
          </div>
        );
      default:
        return (
          <div className="step-content">
            <h2>Unknown Step</h2>
            <p>This step is not configured.</p>
          </div>
        );
    }
  };

  return (
    <div className="form-creation-stepper">
      <div className="stepper-container">
        <div className="stepper-header">
          <Breadcrumbs items={breadcrumbItems} />
        </div>
        
        <div className="stepper-workflow">
          <Stepper
            steps={stepperData}
            currentStep={currentStep}
            onStepClick={handleStepClick}
            extended={true}
            showConnectors={true}
          />
        </div>

        <div className="stepper-main-content">
          <div className="step-content-wrapper">
            {renderStepContent()}
          </div>

          <div className="stepper-navigation">
            <div className="step-indicator">
              Step {currentStep + 1} of {stepperData.length}
            </div>
            <button
              className="btn-primary"
              onClick={handleNext}
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FormCreationStepper;