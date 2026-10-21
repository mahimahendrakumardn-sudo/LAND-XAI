import React, { createContext, useContext, useState, useEffect } from 'react';
import { healthApi } from '../services/api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  const [apiHealth, setApiHealth] = useState(false);
  const [userInfo, setUserInfo] = useState({ name: 'Researcher', role: 'Admin' });

  useEffect(() => {
    const checkHealth = async () => {
      try {
        await healthApi.check();
        setApiHealth(true);
      } catch (err) {
        setApiHealth(false);
      }
    };
    checkHealth();
    // In a real app, this might poll periodically or use websockets
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <AppContext.Provider value={{ apiHealth, userInfo }}>
      {children}
    </AppContext.Provider>
  );
};

export const useAppContext = () => useContext(AppContext);
