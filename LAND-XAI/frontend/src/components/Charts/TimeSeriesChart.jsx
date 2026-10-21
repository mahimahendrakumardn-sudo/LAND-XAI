import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A'
};

const TimeSeriesChart = ({ data }) => {
  // Continuous 2022–2026 multi-temporal trajectory area trends (sq km)
  const chartData = data || [
    { year: '2022', 'Built-up': 195, 'Cropland': 415, 'Tree/Forest': 310 },
    { year: '2023', 'Built-up': 225, 'Cropland': 390, 'Tree/Forest': 295 },
    { year: '2024', 'Built-up': 260, 'Cropland': 365, 'Tree/Forest': 280 },
    { year: '2025', 'Built-up': 295, 'Cropland': 335, 'Tree/Forest': 270 },
    { year: '2026', 'Built-up': 345, 'Cropland': 305, 'Tree/Forest': 260 },
  ];

  return (
    <div className="card h-full" style={{ height: '100%', minHeight: '300px', display: 'flex', flexDirection: 'column' }}>
      <h3 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '0.75rem', color: 'var(--color-text)' }}>
        Multi-Temporal Trajectory Dynamics (2022–2026 Epochs in km²)
      </h3>
      <div style={{ flex: 1, minHeight: 0 }}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="year" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="Built-up" stroke={COLORS['Built-up']} strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
            <Line type="monotone" dataKey="Cropland" stroke={COLORS['Cropland']} strokeWidth={2} dot={{ r: 4 }} />
            <Line type="monotone" dataKey="Tree/Forest" stroke={COLORS['Tree/Forest']} strokeWidth={2} dot={{ r: 4 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default TimeSeriesChart;
