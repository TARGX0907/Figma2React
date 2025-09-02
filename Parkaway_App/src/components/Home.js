import React, { useState } from 'react';
import '../styles/Home.css';

const Home = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSpot, setSelectedSpot] = useState(null);

  const handleBookParkingSpot = () => {
    // Navigate to booking page - will be implemented in next frames
    console.log('Book parking spot clicked');
    alert('Booking functionality will be implemented in the next update!');
  };

  const handleSearch = (e) => {
    setSearchQuery(e.target.value);
  };

  const handleParkingMarkerClick = (spotId) => {
    setSelectedSpot(spotId);
    console.log(`Selected parking spot: ${spotId}`);
  };

  const handleZoomIn = () => {
    console.log('Zoom in');
  };

  const handleZoomOut = () => {
    console.log('Zoom out');
  };

  const handleLocationCenter = () => {
    console.log('Center on user location');
  };

  return (
    <div className="home">
      <div className="home__content">
        {/* Main map container */}
        <div className="home__map-container">
          <div className="home__map">
            <img 
              src="./src/assets/images/parking_map.svg" 
              alt="Parking lot map showing available spots"
              className="map-image"
            />
            
            {/* Map overlay with interactive elements */}
            <div className="map-overlay">
              {/* Parking spot markers */}
              <div 
                className="parking-marker available"
                style={{ top: '30%', left: '40%' }}
                onClick={() => handleParkingMarkerClick('A1')}
                title="Parking Spot A1 - Available"
              ></div>
              <div 
                className="parking-marker occupied"
                style={{ top: '50%', left: '60%' }}
                onClick={() => handleParkingMarkerClick('B2')}
                title="Parking Spot B2 - Occupied"
              ></div>
              <div 
                className="parking-marker available"
                style={{ top: '70%', left: '30%' }}
                onClick={() => handleParkingMarkerClick('C3')}
                title="Parking Spot C3 - Available"
              ></div>
              <div 
                className="parking-marker reserved"
                style={{ top: '45%', left: '25%' }}
                onClick={() => handleParkingMarkerClick('D4')}
                title="Parking Spot D4 - Reserved"
              ></div>
            </div>

            {/* Map controls */}
            <div className="map-controls">
              <button 
                className="map-control-button"
                onClick={handleZoomIn}
                aria-label="Zoom in"
              >
                <span className="zoom-in">+</span>
              </button>
              <button 
                className="map-control-button"
                onClick={handleZoomOut}
                aria-label="Zoom out"
              >
                <span className="zoom-out">-</span>
              </button>
              <button 
                className="map-control-button location-button"
                onClick={handleLocationCenter}
                aria-label="Center on my location"
              >
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="3" stroke="currentColor" strokeWidth="2"/>
                  <path d="M10 1v6m0 6v6m9-10h-6m-6 0H1" stroke="currentColor" strokeWidth="2"/>
                </svg>
              </button>
            </div>
          </div>
        </div>

        {/* Bottom section with search and booking */}
        <div className="home__bottom-section">
          {/* Search section */}
          <div className="home__search-section">
            <div className="search-header">
              <h2 className="search-title">Find Parking</h2>
              <button className="filter-button" aria-label="Filter options">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M2 4h12M4 8h8M6 12h4" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                </svg>
                Filter
              </button>
            </div>
            
            <div className="search-input-container">
              <svg className="search-icon" width="20" height="20" viewBox="0 0 20 20" fill="none">
                <circle cx="9" cy="9" r="6" stroke="currentColor" strokeWidth="2"/>
                <path d="M16 16l-3-3" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
              </svg>
              <input
                type="text"
                value={searchQuery}
                onChange={handleSearch}
                placeholder="Search parking locations..."
                className="search-input"
                aria-label="Search parking locations"
              />
            </div>

            {/* Quick stats */}
            <div className="quick-stats">
              <div className="stat-item">
                <div className="stat-number">12</div>
                <div className="stat-label">Available</div>
              </div>
              <div className="stat-item">
                <div className="stat-number">8</div>
                <div className="stat-label">Occupied</div>
              </div>
              <div className="stat-item">
                <div className="stat-number">3</div>
                <div className="stat-label">Reserved</div>
              </div>
            </div>
          </div>

          {/* Booking section */}
          <div className="home__booking-section">
            <div className="booking-info">
              <h3 className="booking-title">Ready to Park?</h3>
              <p className="booking-subtitle">
                {selectedSpot ? `Selected: Spot ${selectedSpot}` : 'Select a spot on the map or search above'}
              </p>
            </div>

            <button 
              className="home__book-button"
              onClick={handleBookParkingSpot}
              aria-label="Book selected parking spot"
              disabled={!selectedSpot && !searchQuery}
            >
              <div className="book-rectangle">
                <span className="book-text">
                  {selectedSpot ? `BOOK SPOT ${selectedSpot}` : 'BOOK PARKING SPOT'}
                </span>
              </div>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;