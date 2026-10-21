import React, { useEffect } from 'react';
import { useMap } from 'react-leaflet';
import L from 'leaflet';

const MapLegend = () => {
  const map = useMap();

  useEffect(() => {
    const legend = L.control({ position: 'bottomright' });

    legend.onAdd = () => {
      const div = L.DomUtil.create('div', 'info legend');
      div.style.backgroundColor = 'rgba(255, 255, 255, 0.9)';
      div.style.padding = '10px';
      div.style.borderRadius = '5px';
      div.style.boxShadow = '0 1px 3px rgba(0,0,0,0.2)';
      div.style.fontSize = '12px';
      
      const classes = [
        { name: 'Built-up', color: '#E41A1C' },
        { name: 'Cropland', color: '#FFD700' },
        { name: 'Tree/Forest', color: '#4DAF4A' },
        { name: 'Grassland', color: '#A6D854' },
        { name: 'Water', color: '#377EB8' },
        { name: 'Bare', color: '#D2B48C' }
      ];

      let labels = ['<strong style="display:block; margin-bottom:5px;">LULC Classes</strong>'];
      
      classes.forEach(c => {
        labels.push(
          `<div style="display:flex; align-items:center; margin-bottom:3px;">
            <i style="background:${c.color}; width:15px; height:15px; display:inline-block; margin-right:8px; border:1px solid #999;"></i>
            ${c.name}
          </div>`
        );
      });

      div.innerHTML = labels.join('');
      return div;
    };

    legend.addTo(map);

    return () => {
      legend.remove();
    };
  }, [map]);

  return null;
};

export default MapLegend;
