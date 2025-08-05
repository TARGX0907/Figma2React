import React, { useState } from 'react';
import AppBar from '../components/AppBar';
import Breadcrumbs from '../components/Breadcrumbs';
import Stepper from '../components/Stepper';
import HelpChatbot from '../components/HelpChatbot';
import '../styles/Form1HelpChatbot.css';

const NotificationIcon = () => (
  <svg width="40" height="40" viewBox="0 0 40 40" fill="none">
    <path d="M20 6.66667C16.3181 6.66667 13.3333 9.65149 13.3333 13.3333V16.6667C13.3333 18.8758 12.5714 20.9841 11.1783 22.6092L9.77167 24.3333H30.2283L28.8217 22.6092C27.4286 20.9841 26.6667 18.8758 26.6667 16.6667V13.3333C26.6667 9.65149 23.6819 6.66667 20 6.66667Z" fill="currentColor"/>
    <path d="M17.5 30C17.5 31.3807 18.6193 32.5 20 32.5C21.3807 32.5 22.5 31.3807 22.5 30H17.5Z" fill="currentColor"/>
  </svg>
);

const Avatar = ({ initials = "OP" }) => (
  <div className="avatar">
    <span className="avatar-text">{initials}</span>
    <div className="avatar-badge" aria-hidden="true"></div>
  </div>
);

const Form1HelpChatbot = () => {
  const [isHelpOpen, setIsHelpOpen] = useState(false);

  const breadcrumbItems = [
    { label: 'Dashboard', current: false },
    { label: 'Create', current: false },
    { label: 'Form', current: true }
  ];

  const stepperSteps = [
    { label: 'Start' },
    { label: 'Organisation Domain' },
    { label: 'Data' },
    { label: 'ETL' },
    { label: 'Review' },
    { label: 'Result' }
  ];

  const currentStep = 1; // Organisation Domain step is active

  const handleHelpToggle = () => {
    setIsHelpOpen(!isHelpOpen);
  };

  return (
    <div className="form1-help-chatbot">
      {/* App Bar */}
      <AppBar title="NormSafe">
        <div className="toolbar-actions">
          <button className="notification-btn" aria-label="Notifications">
            <NotificationIcon />
          </button>
          <Avatar initials="OP" />
        </div>
      </AppBar>

      {/* Main Content */}
      <main className="main-content">
        <div className="content-container">
          {/* Paper Container */}
          <div className="paper-container">
            {/* Breadcrumbs */}
            <Breadcrumbs items={breadcrumbItems} />
            
            {/* Divider */}
            <div className="divider" aria-hidden="true"></div>
            
            {/* Stepper */}
            <Stepper steps={stepperSteps} currentStep={currentStep} />
            
            {/* Form Content Area */}
            <div className="form-content">
              <div className="form-placeholder">
                <h2 className="form-title">Organisation Domain</h2>
                <p className="form-description">
                  Configure your organisation's domain settings to proceed with the data setup.
                </p>
                
                <div className="form-fields">
                  <div className="field-group">
                    <label htmlFor="domain" className="field-label">Domain Name</label>
                    <input 
                      type="text" 
                      id="domain"
                      className="field-input"
                      placeholder="Enter your domain name"
                      aria-describedby="domain-help"
                    />
                    <div id="domain-help" className="field-help">
                      Enter the domain name for your organisation
                    </div>
                  </div>
                  
                  <div className="field-group">
                    <label htmlFor="subdomain" className="field-label">Subdomain (Optional)</label>
                    <input 
                      type="text" 
                      id="subdomain"
                      className="field-input"
                      placeholder="Enter subdomain"
                    />
                  </div>
                </div>
                
                <div className="form-actions">
                  <button className="btn btn-secondary">Back</button>
                  <button className="btn btn-primary">Continue</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Help & Chatbot */}
      <HelpChatbot isOpen={isHelpOpen} onToggle={handleHelpToggle} />
    </div>
  );
};

export default Form1HelpChatbot;