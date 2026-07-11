import api from './api';

export const predictionService = {
  predict: async (features: Record<string, any>) => {
    const res = await api.post('/api/predict', { features });
    return res.data;
  },
  uploadPcap: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await api.post('/api/upload-pcap', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },
};
