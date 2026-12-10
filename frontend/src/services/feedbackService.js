import apiClient from './apiClient';

export const feedbackService = {
  getOverview: async () => {
    const response = await apiClient.get('/feedback/overview');
    return response.data;
  },

  getTrend: async (days = 30) => {
    const response = await apiClient.get('/feedback/trend', {
      params: { days }
    });
    return response.data;
  },

  getFeedbackList: async (params) => {
    const response = await apiClient.get('/feedback/', { params });
    return response.data;
  },

  exportFeedback: async (params) => {
    const response = await apiClient.get('/feedback/export', {
      params,
      responseType: 'blob'
    });
    return response.data;
  }
};
