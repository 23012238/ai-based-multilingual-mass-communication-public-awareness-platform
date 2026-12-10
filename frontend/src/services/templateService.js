import apiClient from './apiClient';

export const templateService = {
  getTemplates: async (params = {}) => {
    const response = await apiClient.get('/templates', { params });
    return response.data;
  },

  getTemplateById: async (id) => {
    const response = await apiClient.get(`/templates/${id}`);
    return response.data;
  },

  createTemplate: async (data) => {
    const response = await apiClient.post('/templates', data);
    return response.data;
  },

  updateTemplate: async (id, data) => {
    const response = await apiClient.put(`/templates/${id}`, data);
    return response.data;
  },

  deleteTemplate: async (id) => {
    const response = await apiClient.delete(`/templates/${id}`);
    return response.data;
  },

  previewTemplate: async (id, sample_data = {}) => {
    const response = await apiClient.post(`/templates/${id}/preview`, { sample_data });
    return response.data;
  }
};
