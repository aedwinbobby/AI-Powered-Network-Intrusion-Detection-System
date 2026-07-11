import api from './api';
import type { StatisticsResponse } from '../types/statistics';

export const statsService = {
  getStatistics: async (): Promise<StatisticsResponse> => {
    const res = await api.get<StatisticsResponse>('/api/statistics');
    return res.data;
  },
  getMetrics: async () => {
    const res = await api.get('/api/metrics');
    return res.data;
  },
  getHealth: async () => {
    const res = await api.get('/api/health');
    return res.data;
  },
  getHistory: async (params: Record<string, any> = {}) => {
    const res = await api.get('/api/history', { params });
    return res.data;
  },
};
