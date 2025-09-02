import React, { useState } from 'react';
import '../styles/SignUpModal.css';

const SignUpModal = ({ isOpen, onClose, onSignInClick }) => {
  const [formData, setFormData] = useState({
    fullName: 'Bob Smith',
    email: 'BobSmith22@gmail.com',
    mobileNumber: '16538552163'
  });

  const [selectedCountry, setSelectedCountry] = useState('US');

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Handle OTP send logic here
    console.log('Sending OTP to:', formData);
    // Navigate to OTP verification frame
    onClose();
  };

  const handleSignInClick = () => {
    if (onSignInClick) {
      onSignInClick();
    }
  };

  if (!isOpen) return null;

  return (
    <>
      <div className="modal-overlay" onClick={onClose} />
      <div className="sign-up-modal">
        <h2 className="modal-title">Let's get you started</h2>
        
        <p className="modal-description">
          You can either Register with Mobile Number Or Email Address<br />
          You will get a One Time Password regarding registeration.
        </p>

        <form onSubmit={handleSubmit}>
          {/* Full Name Field */}
          <div className="form-group">
            <label className="form-label">Full Name</label>
            <input
              type="text"
              name="fullName"
              value={formData.fullName}
              onChange={handleInputChange}
              className="form-input"
              placeholder="Bob Smith"
              required
            />
          </div>

          {/* Mobile Number Field */}
          <div className="form-group">
            <label className="form-label">Mobile Number</label>
            <div className="phone-input-container">
              <div className="country-selector">
                <div className="flag-icon">
                  {selectedCountry === 'US' ? (
                    <svg width="30" height="30" viewBox="0 0 30 30" fill="none">
                      <rect width="30" height="30" rx="2" fill="#B22234"/>
                      <rect y="2.31" width="30" height="2.15" fill="white"/>
                      <rect y="6.62" width="30" height="2.15" fill="white"/>
                      <rect y="10.92" width="30" height="2.15" fill="white"/>
                      <rect y="15.23" width="30" height="2.15" fill="white"/>
                      <rect y="19.54" width="30" height="2.15" fill="white"/>
                      <rect y="23.85" width="30" height="2.15" fill="white"/>
                      <rect width="14.06" height="14.06" fill="#3C3B6E"/>
                    </svg>
                  ) : (
                    <svg width="30" height="30" viewBox="0 0 30 30" fill="none">
                      <rect width="30" height="10" fill="#FF9933"/>
                      <rect y="10" width="30" height="10" fill="white"/>
                      <rect y="20" width="30" height="10" fill="#138808"/>
                      <circle cx="15" cy="15" r="3" fill="#000080"/>
                    </svg>
                  )}
                </div>
                <svg className="chevron-icon" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </div>
              <input
                type="tel"
                name="mobileNumber"
                value={formData.mobileNumber}
                onChange={handleInputChange}
                className="form-input phone-input"
                placeholder="16538552163"
                required
              />
            </div>
          </div>

          {/* Divider */}
          <div className="divider">
            <span className="divider-text">or</span>
          </div>

          {/* Email Address Field */}
          <div className="form-group">
            <label className="form-label">Email Address</label>
            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleInputChange}
              className="form-input"
              placeholder="BobSmith22@gmail.com"
              required
            />
          </div>

          {/* Submit Button */}
          <button type="submit" className="submit-button">
            Send One Time Password
          </button>
        </form>

        {/* Sign In Link */}
        <div className="sign-in-link">
          <span className="sign-in-text">
            Already a user?
            <span className="sign-in-link-text" onClick={handleSignInClick}>
              Sign in
            </span>
          </span>
        </div>
      </div>
    </>
  );
};

export default SignUpModal;