import React from 'react';

const StatusBadge = ({ status, text }) => {
  let badgeClass = 'badge';
  
  switch (status?.toLowerCase()) {
    case 'active':
    case 'success':
    case 'online':
      badgeClass += ' badge-active';
      break;
    case 'warning':
    case 'medium':
      badgeClass += ' badge-warning';
      break;
    case 'critical':
    case 'danger':
    case 'high':
      badgeClass += ' badge-critical';
      break;
    default:
      badgeClass += ' badge-default'; // Needs a default grey style if added later
      break;
  }

  return <span className={badgeClass}>{text || status}</span>;
};

export default StatusBadge;
