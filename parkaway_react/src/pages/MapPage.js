import React from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/MapPage.css';
import Ellipse from '../components/Ellipse';
import mapBackgroundImage from '../assets/images/map_background.svg';

const MapPage = () => {
  const navigate = useNavigate();

  const handleGoBack = () => {
    navigate(-1);
  };

  const handleGoHome = () => {
    navigate('/home');
  };

  const handleTurnOnMaps = () => {
    // Here you would implement the actual Google Maps integration
    // For now, we'll just show an alert
    alert('Connecting to Google Maps...');
  };

  return (
    <div className="map-page">
      <img src={mapBackgroundImage} alt="Map Background" className="map-background" />
      
      {/* Top Bar */}
      <div className="top-bar">
        <div className="home-icon" onClick={handleGoHome}>
          <svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M-334 -413.82H-294V-376H-334V-413.82Z" fill="black"/>
            <path d="M-329 -394.333H-299V-376H-329V-394.333Z" fill="black"/>
            <path d="M-334 -413.82L-294.001 -413.82L-314 -393.5L-334 -413.82Z" fill="black"/>
            <path d="M-308.167 -411H-300.667V-403.5H-308.167V-411Z" fill="black"/>
          </svg>
        </div>
        
        <div className="app-title">
          <Ellipse />
          <h1 className="app-title-text">PARKAWAY</h1>
        </div>
        
        <div className="menu-icon" onClick={() => navigate('/menu')}>
          <svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M-9 -405H21V-385H-9V-405Z" fill="#020202"/>
          </svg>
        </div>
      </div>
      
      {/* User Greeting */}
      <div className="user-greeting">
        <h2>HELLO TARUN.G</h2>
      </div>
      
      {/* Google Maps Logo */}
      <div className="google-maps-logo">
        <svg width="90" height="90" viewBox="0 0 90 90" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M-158.24 15.4789H-118.58V62.3665H-158.24V15.4789Z" fill="#CCCCCC"/>
          <path d="M-190.207 21.2177H-125.048V72H-190.207V21.2177Z" fill="#5183F8"/>
          <path d="M-197.921 -7.34115H-139.277V64.8366H-197.921V-7.34115Z" fill="#28B447"/>
          <path d="M-158.043 31.3103H-118.58V72H-158.043V31.3103Z" fill="#F2F2F2"/>
          <path d="M-197.921 14.2014H-136.734V72H-197.921V14.2014Z" fill="#FFD837"/>
          <path d="M-190.623 -0.791542H-167.793V22.0386H-190.623V-0.791542Z" fill="white"/>
          <path d="M-150.879 -18H-108.079V50.1107H-150.879V-18Z" fill="#F14336"/>
          <path d="M-140.869 -7.98979H-118.091V14.7878H-140.869V-7.98979Z" fill="#7E2D25"/>
        </svg>
      </div>
      
      {/* Turn On Google Maps Button */}
      <div className="turn-on-maps" onClick={handleTurnOnMaps}>
        <h3>TURN ON<br />GOOGLE MAPS</h3>
      </div>
      
      {/* Bottom Navigation Bar */}
      <div className="bottom-nav">
        <div className="back-button" onClick={handleGoBack}>
          <svg width="50" height="50" viewBox="0 0 50 50" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M-52.25 358.583L-41.8333 358.583L-41.8333 379.417L-52.25 379.417L-52.25 358.583Z" fill="#020202"/>
          </svg>
        </div>
        
        <div className="home-button" onClick={handleGoHome}>
          <svg width="30" height="30" viewBox="0 0 30 30" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M-165.5 356.5H-140.5V381.5H-165.5V356.5Z" fill="#020202"/>
          </svg>
        </div>
        
        <div className="checkbox">
          {/* This would be your checkbox component */}
        </div>
      </div>
    </div>
  );
};

export default MapPage;