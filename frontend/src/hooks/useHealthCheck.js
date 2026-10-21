import { useState, useEffect } from 'react';
import { healthApi } from '../services/api';

export const useHealthCheck = (intervalMs = 30000) => {
  const [isHealthy, setIsHealthy] = useState(true);

  useEffect(() => {
    let mounted = true;

    const check = async () => {
      try {
        await healthApi.check();
        if (mounted) setIsHealthy(true);
      } catch (err) {
        if (mounted) setIsHealthy(false);
      }
    };

    check();
    const intervalId = setInterval(check, intervalMs);

    return () => {
      mounted = false;
      clearInterval(intervalId);
    };
  }, [intervalMs]);

  return isHealthy;
};
