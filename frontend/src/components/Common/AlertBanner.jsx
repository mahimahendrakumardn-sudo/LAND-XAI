import React from 'react';

const AlertBanner = ({ type = 'warning', message, onClose }) => {
  const bannerClass = `alert-banner alert-banner-${type}`;
  
  return (
    <div className={bannerClass}>
      <span>{message}</span>
      {onClose && (
        <button 
          onClick={onClose} 
          style={{ background: 'transparent', border: 'none', cursor: 'pointer', fontSize: '1.2rem', color: 'inherit' }}
        >
          &times;
        </button>
      )}
    </div>
  );
};

export default AlertBanner;
