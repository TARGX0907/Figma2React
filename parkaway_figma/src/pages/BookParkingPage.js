import React from 'react';

const BookParkingPage = () => {
  return (
    <div style={{
      width: 390,
      height: 844,
      background: '#fff',
      position: 'relative',
      fontFamily: 'IM FELL DW Pica SC, Kalam, serif',
      overflow: 'hidden',
    }}>
      {/* Background Ellipse */}
      <div style={{
        position: 'absolute',
        left: 0,
        top: 120,
        width: 303,
        height: 127,
        background: 'rgba(102, 208, 253, 1)',
        borderRadius: '50%',
        zIndex: 1,
      }} />
      {/* PARKAWAY Title */}
      <div style={{
        position: 'absolute',
        left: 20,
        top: 150,
        width: 287,
        height: 36,
        fontSize: 40,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        PARKAWAY
      </div>
      {/* BOOK THE PARKING SPOT Text */}
      <div style={{
        position: 'absolute',
        left: 68,
        top: 600,
        width: 254,
        height: 74,
        fontSize: 30,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
        cursor: 'pointer',
      }}>
        BOOK THE PARKING SPOT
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
      {/* Placeholder for images */}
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
        {/* Images would be placed here */}
      </div>
    </div>
  );
};

export default BookParkingPage;
