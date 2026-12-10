import apiClient from './apiClient';

export const analyticsService = {
  getSummary: async () => {
    const response = await apiClient.get('/analytics/summary');
    return response.data;
  },

  getChannels: async () => {
    const response = await apiClient.get('/analytics/channels');
    return response.data;
  },

  getLanguages: async () => {
    const response = await apiClient.get('/analytics/languages');
    return response.data;
  },
};
