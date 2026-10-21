import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Header from './Header';
import Sidebar from './Sidebar';
import AiAssistantDrawer from '../Assistant/AiAssistantDrawer';
import { FiCpu, FiMessageSquare } from 'react-icons/fi';

const AppLayout = () => {
  const [isAssistantOpen, setIsAssistantOpen] = useState(false);

  return (
    <div className="app-layout">
      <Header />
      <div className="app-main-container">
        <Sidebar />
        <main className="app-content">
          <Outlet />
          <footer className="app-footer">
            Research-oriented system | Data-driven analysis &copy; {new Date().getFullYear()} LAND-XAI
          </footer>
        </main>
      </div>

      {/* Floating AI Assistant Trigger Button */}
      <button
        onClick={() => setIsAssistantOpen(true)}
        style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          width: '56px',
          height: '56px',
          borderRadius: '50%',
          background: 'linear-gradient(135deg, #2b6cb0 0%, #3182ce 100%)',
          color: '#ffffff',
          border: 'none',
          boxShadow: '0 4px 16px rgba(43, 108, 176, 0.45)',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '24px',
          zIndex: 9999,
          transition: 'transform 0.2s ease, box-shadow 0.2s ease'
        }}
        onMouseOver={(e) => {
          e.currentTarget.style.transform = 'scale(1.08)';
          e.currentTarget.style.boxShadow = '0 6px 20px rgba(43, 108, 176, 0.55)';
        }}
        onMouseOut={(e) => {
          e.currentTarget.style.transform = 'scale(1)';
          e.currentTarget.style.boxShadow = '0 4px 16px rgba(43, 108, 176, 0.45)';
        }}
        title="Open AI Geospatial Assistant"
      >
        <FiCpu />
      </button>

      {/* Slide-over Assistant Drawer */}
      <AiAssistantDrawer isOpen={isAssistantOpen} onClose={() => setIsAssistantOpen(false)} />
    </div>
  );
};

export default AppLayout;
