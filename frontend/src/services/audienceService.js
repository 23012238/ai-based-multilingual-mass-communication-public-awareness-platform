import apiClient from './apiClient';

export const audienceService = {
  getAudiences: async (params = {}) => {
    const response = await apiClient.get('/audience', { params });
    return response.data;
  },

  getAudienceById: async (id) => {
    const response = await apiClient.get(`/audience/${id}`);
    return response.data;
  },

  createAudience: async (data) => {
    const response = await apiClient.post('/audience', data);
    return response.data;
  },

  updateAudience: async (id, data) => {
    const response = await apiClient.put(`/audience/${id}`, data);
    return response.data;
  },

  deleteAudience: async (id) => {
    const response = await apiClient.delete(`/audience/${id}`);
    return response.data;
  },

  importAudiences: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post('/audience/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  // Segmentation Engine APIs
  previewSegment: async (criteria) => {
    const response = await apiClient.post('/audience/segments/preview', { criteria });
    return response.data;
  },

  createSegment: async (data) => {
    const response = await apiClient.post('/audience/segments', data);
    return response.data;
  },

  getSegments: async () => {
    const response = await apiClient.get('/audience/segments');
    return response.data;
  },

  getSegmentById: async (id) => {
    const response = await apiClient.get(`/audience/segments/${id}`);
    return response.data;
  },

  deleteSegment: async (id) => {
    const response = await apiClient.delete(`/audience/segments/${id}`);
    return response.data;
  }
};
