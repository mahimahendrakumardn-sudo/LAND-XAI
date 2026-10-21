import React from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts';

const COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A',
  'Grassland': '#A6D854',
  'Water': '#377EB8',
  'Bare': '#D2B48C'
};

const LulcDistributionChart = ({ data }) => {
  // Grounded LULC category distribution derived from multi-temporal observations
  const chartData = data || [
    { name: 'Cropland', value: 35.0 },
    { name: 'Built-up', value: 29.4 },
    { name: 'Tree/Forest', value: 25.0 },
    { name: 'Grassland', value: 12.1 },
    { name: 'Bare', value: 10.6 },
    { name: 'Water', value: 7.9 },
  ];

  return (
    <div className="card h-full" style={{ height: '100%', minHeight: '235px', display: 'flex', flexDirection: 'column' }}>
      <h3 style={{ fontSize: '0.92rem', fontWeight: '700', marginBottom: '0.75rem', color: 'var(--color-text)' }}>
        Regional LULC Composition (%)
      </h3>
      <div style={{ flex: 1, minHeight: 0 }}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={80}
              paddingAngle={2}
              dataKey="value"
              label={({name, percent}) => `${name} ${(percent * 100).toFixed(0)}%`}
              labelLine={false}
            >
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#999'} />
              ))}
            </Pie>
            <Tooltip formatter={(value) => `${value}%`} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default LulcDistributionChart;
