import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  MdDashboard, 
  MdEvent, 
  MdNotifications, 
  MdPublic, 
  MdSatellite, 
  MdShield
} from 'react-icons/md';
import { useAppContext } from '../../context/AppContext';

const Header = () => {
  const { apiHealth } = useAppContext();

  return (
    <header className="app-header">
      {/* Brand & Title */}
      <div className="app-header-left">
        <div style={{
          width: '36px',
          height: '36px',
          borderRadius: '10px',
          background: 'linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 2px 10px rgba(37, 99, 235, 0.4)'
        }}>
          <MdPublic size={22} color="#ffffff" />
        </div>
        <div>
          <div className="app-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ fontWeight: '800', letterSpacing: '-0.02em', fontSize: '1.15rem' }}>LAND-XAI</span>
            <span style={{ 
              fontSize: '0.62rem', 
              fontWeight: '700', 
              letterSpacing: '0.06em', 
              padding: '0.15rem 0.5rem', 
              borderRadius: '9999px', 
              background: 'rgba(37, 99, 235, 0.25)', 
              color: '#93c5fd',
              border: '1px solid rgba(59, 130, 246, 0.4)',
              textTransform: 'uppercase'
            }}>
              Karnataka
            </span>
          </div>
          <div className="app-subtitle" style={{ fontSize: '0.72rem', color: '#94a3b8' }}>
            Statewide Land Transformation Intelligence
          </div>
        </div>
      </div>
      
      {/* Exact 5 Core Navigation Tabs */}
      <nav className="app-nav">
        <NavLink to="/" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"} end>
          <MdDashboard size={17} /> Dashboard
        </NavLink>
        <NavLink to="/satellite" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"}>
          <MdSatellite size={17} /> Satellite Imagery
        </NavLink>
        <NavLink to="/events" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"}>
          <MdEvent size={17} /> Change Events
        </NavLink>
        <NavLink to="/risk" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"}>
          <MdShield size={17} /> Risk & Hotspots
        </NavLink>
        <NavLink to="/alerts" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"}>
          <MdNotifications size={17} /> Alerts
        </NavLink>
      </nav>

      {/* Header Right Actions */}
      <div className="app-header-right" style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        {/* Live Operational Status */}
        <div className="status-pill" style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 10px',
          borderRadius: '9999px',
          background: 'rgba(15, 23, 42, 0.7)',
          border: '1px solid rgba(255, 255, 255, 0.1)',
          fontSize: '11px',
          color: '#cbd5e1'
        }}>
          <span className={`status-dot ${apiHealth ? 'online' : 'offline'}`} style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            backgroundColor: apiHealth ? '#10b981' : '#ef4444',
            boxShadow: apiHealth ? '0 0 8px #10b981' : 'none'
          }}></span>
          <span>{apiHealth ? 'Live Feed' : 'Connecting...'}</span>
        </div>
      </div>
    </header>
  );
};

export default Header;
