import React, { createContext, useContext, useState, useEffect } from 'react';
import { healthApi } from '../services/api';

const AppContext = createContext();

export const AppProvider = ({ children }) => {
  const [apiHealth, setApiHealth] = useState(false);
  const [dbHealth, setDbHealth] = useState({ connected: false, records: 0, transactions: 0, engine: 'SQLite WAL' });
  const [userInfo, setUserInfo] = useState({ name: 'Researcher', role: 'Admin' });

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await healthApi.check();
        setApiHealth(true);
        const sys = res?.system_info || {};
        setDbHealth({
          connected: Boolean(res?.database_connectivity),
          records: Number(sys.database_records || 0),
          transactions: Number(sys.database_transactions || 0),
          engine: sys.database_engine || 'SQLite WAL'
        });
      } catch (err) {
        setApiHealth(false);
        setDbHealth(prev => ({ ...prev, connected: false }));
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <AppContext.Provider value={{ apiHealth, dbHealth, userInfo }}>
      {children}
    </AppContext.Provider>
  );
};

export const useAppContext = () => useContext(AppContext);
