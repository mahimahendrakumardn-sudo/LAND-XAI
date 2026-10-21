import React, { createContext, useContext, useState } from 'react';

const FilterContext = createContext();

export const FilterProvider = ({ children }) => {
  const [filters, setFilters] = useState({
    studyAreaId: 'karnataka',
    dateRange: { start: '2022-01-01', end: '2026-12-31' },
    lulcClasses: ['Built-up', 'Cropland', 'Tree/Forest', 'Grassland', 'Water', 'Bare'],
    riskLevel: 'All',
    activeLayers: ['Current LULC'],
  });

  const updateFilters = (newFilters) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  };

  return (
    <FilterContext.Provider value={{ filters, updateFilters }}>
      {children}
    </FilterContext.Provider>
  );
};

export const useFilters = () => useContext(FilterContext);
