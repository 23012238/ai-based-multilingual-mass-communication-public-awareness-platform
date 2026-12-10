import apiClient from './apiClient';

export const aiService = {
  previewTranslation: async (payload) => {
    const response = await apiClient.post('/ai/preview-translation', payload);
    return response.data;
  },
  generateContent: async (payload) => {
    const response = await apiClient.post('/ai/generate-content', payload);
    return response.data;
  },
  translateContent: async (payload) => {
    const response = await apiClient.post('/ai/translate', payload);
    return response.data;
  },
  runComplianceCheck: async (payload) => {
    const response = await apiClient.post('/ai/compliance-check', payload);
    return response.data;
  },
  personalizeContent: async (payload) => {
    const response = await apiClient.post('/ai/personalize', payload);
    return response.data;
  }
};
