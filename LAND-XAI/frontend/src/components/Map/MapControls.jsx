import React from 'react';

const MapControls = () => {
  // Placeholder for advanced controls like opacity slider
  return (
    <div style={{ position: 'absolute', top: 10, left: 50, zIndex: 1000, background: 'white', padding: '10px', borderRadius: '4px', boxShadow: '0 1px 4px rgba(0,0,0,0.3)' }}>
      <label style={{ fontSize: '0.8rem', fontWeight: 'bold' }}>Layer Opacity</label>
      <input type="range" min="0" max="100" defaultValue="100" style={{ display: 'block', marginTop: '5px' }} />
    </div>
  );
};

export default MapControls;
