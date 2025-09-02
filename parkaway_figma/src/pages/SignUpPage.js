import React from 'react';

const SignUpPage = () => {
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
        top: 0,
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
        top: 20,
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
      {/* SIGN UP Text */}
      <div style={{
        position: 'absolute',
        left: 64,
        top: 78,
        width: 262,
        height: 57,
        fontSize: 30,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        SIGN UP
      </div>
      {/* OR Text */}
      <div style={{
        position: 'absolute',
        left: 117,
        top: 150,
        width: 60,
        height: 38,
        fontSize: 30,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        OR
      </div>
      {/* LOGIN Text */}
      <div style={{
        position: 'absolute',
        left: 89,
        top: 220,
        width: 138,
        height: 55,
        fontSize: 30,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        LOGIN
      </div>
      {/* USERNAME Field */}
      <div style={{
        position: 'absolute',
        left: 10,
        top: 300,
        width: 371,
        height: 40,
        fontSize: 25,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        USERNAME : _________________
      </div>
      {/* PASSWORD Field */}
      <div style={{
        position: 'absolute',
        left: 14,
        top: 370,
        width: 361,
        height: 41,
        fontSize: 25,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        PASSWORD : __________________
      </div>
      {/* TARUN.G Text */}
      <div style={{
        position: 'absolute',
        left: 93,
        top: 440,
        width: 179,
        height: 34,
        fontSize: 25,
        fontWeight: 400,
        textAlign: 'center',
        color: '#000',
        zIndex: 2,
      }}>
        TARUN.G
      </div>
      {/* Placeholder for image 5 */}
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
    </div>
  );
};

export default SignUpPage;
