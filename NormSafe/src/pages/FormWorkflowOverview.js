import React from 'react';
import AppBar from '../components/AppBar';
import Breadcrumbs from '../components/Breadcrumbs';
import Stepper from '../components/Stepper';
import '../styles/FormWorkflowOverview.css';

const FormWorkflowOverview = () => {
  // Define the breadcrumb items
  const breadcrumbItems = [
    { label: 'Dashboard', href: '/', active: false },
    { label: 'Create', href: '/create', active: false },
    { label: 'Form', href: '/form', active: true }
  ];

  // Define the extended workflow steps
  const workflowSteps = [
    { 
      id: 'start', 
      label: 'Start', 
      status: 'completed',
      description: 'Project initialization and setup'
    },
    { 
      id: 'organization-domain', 
      label: 'Organisation Domain', 
      status: 'active',
      description: 'Define business domain and requirements'
    },
    { 
      id: 'data', 
      label: 'Data', 
      status: 'pending',
      description: 'Data collection and analysis'
    },
    { 
      id: 'etl', 
      label: 'ETL', 
      status: 'pending',
      description: 'Extract, Transform, Load processes'
    },
    { 
      id: 'model', 
      label: 'Model', 
      status: 'pending',
      description: 'Data modeling and structure'
    },
    { 
      id: 'version-controlling', 
      label: 'Version Controlling', 
      status: 'pending',
      description: 'Version management and deployment'
    },
    { 
      id: 'technical', 
      label: 'Technical', 
      status: 'pending',
      description: 'Technical implementation and testing'
    }
  ];

  return (
    <div className="form-workflow-overview">
      <AppBar />
      
      <div className="form-workflow-content">
        <div className="form-workflow-container">
          <div className="breadcrumbs-section">
            <Breadcrumbs items={breadcrumbItems} />
          </div>
          
          <div className="workflow-stepper-section">
            <Stepper 
              steps={workflowSteps}
              currentStep="organization-domain"
              orientation="horizontal"
              extended={true}
            />
          </div>
          
          <div className="workflow-overview-content">
            <div className="workflow-description">
              <h2>Form Creation Workflow</h2>
              <p>
                Follow this comprehensive workflow to create and configure your form. 
                Each step builds upon the previous one to ensure a complete and robust form solution.
              </p>
            </div>
            
            <div className="current-step-details">
              <h3>Current Step: Organisation Domain</h3>
              <div className="step-description">
                <p>
                  Define your business domain and requirements. This foundational step ensures 
                  that your form aligns with your organizational needs and compliance requirements.
                </p>
                <div className="step-actions">
                  <button className="btn-secondary">Previous</button>
                  <button className="btn-primary">Continue</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FormWorkflowOverview;