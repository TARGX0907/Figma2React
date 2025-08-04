import React from 'react';
import { useNavigate } from 'react-router-dom';
import Ellipse from '../components/Ellipse';
import '../styles/HomePage.css';
import homeBackgroundImage from '../assets/images/home_background_image.svg';
import parkingMapImage from '../assets/images/parking_map_image.svg';

/**
 * HomePage component for the Parkaway app
 * Displays the main screen with parking map and booking option
 */
const HomePage = () => {
  const navigate = useNavigate();

  const handleMenuNavigation = () => {
    navigate('/menu');
  };

  const handleBookParking = () => {
    // This would navigate to the booking page in a full implementation
    console.log('Navigate to booking page');
  };

  const handleMapNavigation = () => {
    navigate('/map');
  };

  return (
    <div className="home-page">
      <div className="background-image" style={{ backgroundImage: `url(${homeBackgroundImage})` }} />
      
      {/* Status Bar */}
      <div className="status-bar">
        <span className="status-text">wired</span>
        <div className="status-icons">
          <div className="icon circle"></div>
          <div className="icon square"></div>
          <div className="icon triangle"></div>
        </div>
      </div>

      {/* Header with Logo and Menu */}
      <div className="header">
        <div className="home-icon-container" onClick={() => navigate('/')}>
          <div className="home-icon"></div>
        </div>
        
        <div className="menu-icon-container" onClick={handleMenuNavigation}>
          <div className="menu-icon"></div>
        </div>
      </div>

      {/* Logo Section */}
      <div className="logo-container">
        <Ellipse className="logo-circle">
          <h1 className="logo-text">PARKAWAY</h1>
        </Ellipse>
      </div>

      {/* Parking Map Section */}
      <div className="map-container">
        <img 
          src={parkingMapImage} 
          alt="Parking map showing available spots" 
          className="parking-map"
          loading="lazy"
          onClick={handleMapNavigation}
        />
        <button 
          className="open-maps-button"
          onClick={handleMapNavigation}
        >
          Open Google Maps
        </button>
      </div>

      {/* Parking Car Icon */}
      <div className="parking-icon-container">
        <div className="parking-icon"></div>
      </div>

      {/* Book Parking Button */}
      <button 
        className="book-parking-button"
        onClick={handleBookParking}
        aria-label="Book parking spot"
      >
        BOOK THE PARKING SPOT
      </button>

      {/* Footer */}
      <div className="footer">
        <div className="footer-controls">
          <div className="checkbox-container">
            <input type="checkbox" id="remember-home" />
            <label htmlFor="remember-home" className="visually-hidden">Remember selection</label>
          </div>
          
          <div className="center-icon"></div>
          
          <button className="back-icon-button" aria-label="Navigate back">
            <span className="back-arrow-icon">&#x2190;</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default HomePage;