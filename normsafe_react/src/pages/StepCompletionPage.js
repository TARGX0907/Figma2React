import React from 'react';
import AppBar from '../components/AppBar';
import ActionMenu from '../components/ActionMenu';
import Breadcrumb from '../components/Breadcrumb';
import FormStatus from '../components/FormStatus';
import Button from '../components/Button';
import NavigationCard from '../components/NavigationCard';
import '../styles/StepCompletionPage.css';

const StepCompletionPage = ({ onNavigateToReview, onNavigateToSuccess }) => {
  const breadcrumbItems = [
    { 
      label: 'Home', 
      href: '/', 
      icon: 'Home' 
    },
    { 
      label: 'Assessment', 
      href: '/assessment' 
    },
    { 
      label: 'Step Completion', 
      current: true 
    }
  ];

  const navigationItems = [
    {
      label: 'Form Status: Incomplete',
      icon: 'X',
      active: true,
      disabled: false
    }
  ];

  const handleCompleteForm = () => {
    console.log('Complete form clicked');
    // Navigate to success completion page
    if (onNavigateToSuccess) {
      onNavigateToSuccess();
    }
  };

  const handleNavigationClick = (item, index) => {
    console.log('Navigation item clicked:', item, index);
  };

  return (
    <div className="step-completion-page">
      <AppBar />
      
      <main className="step-completion-page__main" id="main-content">
        <div className="step-completion-page__container">
          <div className="step-completion-page__content">
            <div className="step-completion-page__header">
              <Breadcrumb items={breadcrumbItems} />
              <h1 className="step-completion-page__title">Sasha AI</h1>
            </div>

            <div className="step-completion-page__body">
              <div className="step-completion-page__form-section">
                <FormStatus 
                  status="incomplete"
                  title="Form Status: Incomplete"
                  description="Please complete all required fields to proceed"
                />
                
                <div className="step-completion-page__actions">
                  <Button
                    variant="contained"
                    color="primary"
                    size="large"
                    onClick={handleCompleteForm}
                    fullWidth
                  >
                    Complete Form
                  </Button>
                </div>
              </div>
            </div>
          </div>

          <aside className="step-completion-page__sidebar">
            <NavigationCard
              title="What's Next?"
              items={navigationItems}
              onItemClick={handleNavigationClick}
            />
          </aside>
        </div>
      </main>

      <ActionMenu />
    </div>
  );
};

export default StepCompletionPage;