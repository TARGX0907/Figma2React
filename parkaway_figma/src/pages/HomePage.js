import React from 'react';

const HomePage = () => {
  return (
    <div style={{
      width: 390,
      height: 844,
      background: '#fff',
      position: 'relative',
      fontFamily: 'Kalam, IM FELL DW Pica SC, serif',
      overflow: 'hidden',
    }}>
      {/* Background image placeholder */}
      <div style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: 390,
        height: 841,
        background: 'rgba(133, 133, 133, 0.5)',
        zIndex: 0,
        opacity: 0.5,
      }}>
        {/* Image would be placed here */}
      </div>
      {/* System Bar */}
      <div style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: 390,
        height: 24,
        background: 'rgba(2,2,2,1)',
        color: '#fff',
        display: 'flex',
        alignItems: 'center',
        zIndex: 2,
        paddingLeft: 10,
      }}>
        wired
      </div>
      {/* HOME */}
      <div style={{
        position: 'absolute',
        left: 85,
        top: 203,
        width: 156,
        height: 57,
        fontSize: 34,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        HOME
      </div>
      {/* PROFILE */}
      <div style={{
        position: 'absolute',
        left: 92,
        top: 316,
        width: 172,
        height: 65,
        fontSize: 34,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        PROFILE
      </div>
      {/* SETTINGS */}
      <div style={{
        position: 'absolute',
        left: 98,
        top: 434,
        width: 175,
        height: 53,
        fontSize: 34,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        SETTINGS
      </div>
      {/* NOTIFICATIONS */}
      <div style={{
        position: 'absolute',
        left: 102,
        top: 548,
        width: 250,
        height: 35,
        fontSize: 34,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        NOTIFICATIONS
      </div>
      {/* BACK */}
      <div style={{
        position: 'absolute',
        left: 86,
        top: 101,
        width: 147,
        height: 43,
        fontSize: 34,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        BACK
      </div>
      {/* Icon placeholders */}
      <div style={{
        position: 'absolute',
        left: 20,
        top: 220,
        width: 40,
        height: 40,
        background: '#ccc',
        borderRadius: 8,
        zIndex: 2,
      }}>
        {/* Home icon */}
      </div>
      <div style={{
        position: 'absolute',
        left: 20,
        top: 333,
        width: 40,
        height: 40,
        background: '#ccc',
        borderRadius: 8,
        zIndex: 2,
      }}>
        {/* Profile icon */}
      </div>
      <div style={{
        position: 'absolute',
        left: 20,
        top: 451,
        width: 40,
        height: 40,
        background: '#ccc',
        borderRadius: 8,
        zIndex: 2,
      }}>
        {/* Settings icon */}
      </div>
      <div style={{
        position: 'absolute',
        left: 20,
        top: 565,
        width: 40,
        height: 40,
        background: '#ccc',
        borderRadius: 8,
        zIndex: 2,
      }}>
        {/* Notifications icon */}
      </div>
    </div>
  );
};

export default HomePage;
