import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import AppLayout from './components/Layout/AppLayout';
import Dashboard from './pages/Dashboard';
import SatelliteData from './pages/SatelliteData';
import Events from './pages/Events';
import RiskPrediction from './pages/RiskPrediction';
import Alerts from './pages/Alerts';
import { AppProvider } from './context/AppContext';
import { FilterProvider } from './context/FilterContext';

function App() {
  return (
    <AppProvider>
      <FilterProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<AppLayout />}>
              {/* Exact 5 Core Enterprise Functions */}
              <Route index element={<Dashboard />} />
              <Route path="satellite" element={<SatelliteData />} />
              <Route path="events" element={<Events />} />
              <Route path="risk" element={<RiskPrediction />} />
              <Route path="alerts" element={<Alerts />} />

              {/* Redirect legacy internal prototype paths to clean core routes */}
              <Route path="datacube" element={<Navigate to="/satellite" replace />} />
              <Route path="lulc" element={<Navigate to="/risk" replace />} />
              <Route path="memory" element={<Navigate to="/events" replace />} />
              <Route path="analysis" element={<Navigate to="/risk" replace />} />
              <Route path="validation" element={<Navigate to="/" replace />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </FilterProvider>
    </AppProvider>
  );
}

export default App;
