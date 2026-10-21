import React from 'react';

const StatCard = ({ icon, label, value, change, positive }) => {
  return (
    <div className="card stat-card">
      <div className="stat-card-icon">{icon}</div>
      <div className="stat-card-info">
        <span className="stat-card-label">{label}</span>
        <span className="stat-card-value">{value}</span>
        {change && (
          <span className={`stat-card-change ${positive ? 'positive' : 'negative'}`}>
            {change}
          </span>
        )}
      </div>
    </div>
  );
};

export default StatCard;
