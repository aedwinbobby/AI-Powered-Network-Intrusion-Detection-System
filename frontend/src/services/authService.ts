import api from './api';
import type { LoginRequest, TokenResponse } from '../types/auth';

export const authService = {
  login: async (data: LoginRequest): Promise<TokenResponse> => {
    const res = await api.post<TokenResponse>('/api/auth/login', data);
    return res.data;
  },
  getProfile: async () => {
    const res = await api.get('/api/auth/me');
    return res.data;
  },
};
