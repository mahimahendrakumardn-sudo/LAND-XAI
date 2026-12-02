import React from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';
import { 
  MdDashboard, 
  MdEvent, 
  MdNotifications, 
  MdPublic, 
  MdSatellite, 
  MdShield,
  MdStorage,
  MdLock,
  MdExitToApp,
  MdAccountCircle
} from 'react-icons/md';
import { useAppContext } from '../../context/AppContext';
import { useAuth } from '../../context/AuthContext';

const Header = () => {
  const { apiHealth, dbHealth } = useAppContext();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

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
        <NavLink to="/database" className={({isActive}) => isActive ? "app-nav-link active" : "app-nav-link"}>
          <MdStorage size={17} /> Database
        </NavLink>
      </nav>

      {/* Header Right Actions */}
      <div className="app-header-right" style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        {/* Live Operational Runtime DB Status */}
        <Link to="/database" className="status-pill" style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 10px',
          borderRadius: '9999px',
          background: 'rgba(15, 23, 42, 0.7)',
          border: '1px solid rgba(16, 185, 129, 0.35)',
          fontSize: '11px',
          color: '#cbd5e1',
          textDecoration: 'none'
        }} title="Click to open Live Runtime Database Console">
          <span className={`status-dot ${apiHealth && dbHealth?.connected ? 'online' : 'offline'}`} style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            backgroundColor: apiHealth && dbHealth?.connected ? '#10b981' : '#ef4444',
            boxShadow: apiHealth && dbHealth?.connected ? '0 0 8px #10b981' : 'none'
          }}></span>
          <span>
            {apiHealth && dbHealth?.connected
              ? `Live DB • ${dbHealth.records || 0} Rows`
              : 'Connecting DB...'}
          </span>
        </Link>

        {/* User Account / Access Control Pill */}
        {user ? (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'rgba(30, 41, 59, 0.7)',
            border: '1px solid rgba(59, 130, 246, 0.3)',
            borderRadius: '9999px',
            padding: '3px 10px 3px 6px'
          }}>
            <div style={{
              width: '24px',
              height: '24px',
              borderRadius: '50%',
              background: user.role === 'admin' ? '#2563eb' : (user.role === 'officer' ? '#10b981' : '#8b5cf6'),
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#ffffff',
              fontSize: '11px',
              fontWeight: '700'
            }}>
              {user.role === 'admin' ? 'A' : (user.role === 'officer' ? 'O' : 'S')}
            </div>
            
            <div style={{ display: 'flex', flexDirection: 'column' }}>
              <span style={{ fontSize: '11px', fontWeight: '700', color: '#f1f5f9', lineHeight: 1.1 }}>
                {user.full_name || user.username}
              </span>
              <span style={{ fontSize: '9px', color: '#93c5fd', textTransform: 'uppercase', fontWeight: '600' }}>
                {user.role} • {user.jurisdiction || 'Statewide'}
              </span>
            </div>

            <button
              onClick={handleLogout}
              title="Logout / Switch Account"
              style={{
                background: 'transparent',
                border: 'none',
                color: '#94a3b8',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                padding: '2px',
                marginLeft: '4px'
              }}
            >
              <MdExitToApp size={15} />
            </button>
          </div>
        ) : (
          <Link
            to="/login"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              padding: '4px 12px',
              borderRadius: '9999px',
              background: '#2563eb',
              color: '#ffffff',
              fontSize: '11px',
              fontWeight: '600',
              textDecoration: 'none'
            }}
          >
            <MdLock size={13} /> Login
          </Link>
        )}
      </div>
    </header>
  );
};

export default Header;
