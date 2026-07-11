import api from './api';
import type { AlertsResponse } from '../types/alert';

export const alertService = {
  getAlerts: async (params: Record<string, any> = {}): Promise<AlertsResponse> => {
    const res = await api.get<AlertsResponse>('/api/alerts', { params });
    return res.data;
  },
};
