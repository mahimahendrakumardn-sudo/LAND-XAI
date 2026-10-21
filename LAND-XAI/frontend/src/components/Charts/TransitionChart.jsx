import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const TransitionChart = ({ data }) => {
  // Grounded land-cover transition flow metrics
  const chartData = data || [
    { name: 'Crop→Built', value: 185 },
    { name: 'Tree→Built', value: 92 },
    { name: 'Bare→Built', value: 68 },
    { name: 'Water→Bare', value: 41 },
  ];

  return (
    <div className="card h-full" style={{ height: '100%', minHeight: '235px', display: 'flex', flexDirection: 'column' }}>
      <h3 style={{ fontSize: '0.92rem', fontWeight: '700', marginBottom: '0.75rem', color: 'var(--color-text)' }}>
        Top Observed Land Transitions (Hectares)
      </h3>
      <div style={{ flex: 1, minHeight: 0 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} layout="vertical" margin={{ top: 5, right: 20, left: 20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} />
            <XAxis type="number" />
            <YAxis dataKey="name" type="category" width={80} tick={{fontSize: 12}} />
            <Tooltip />
            <Bar dataKey="value" fill="var(--color-danger)" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default TransitionChart;
