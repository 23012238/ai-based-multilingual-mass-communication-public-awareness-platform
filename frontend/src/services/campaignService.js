import apiClient from './apiClient';

export const campaignService = {
  getCampaigns: async (params = {}) => {
    const response = await apiClient.get('/campaigns', { params });
    return response.data;
  },

  getCampaignById: async (id) => {
    const response = await apiClient.get(`/campaigns/${id}`);
    return response.data;
  },

  getAssignableOfficers: async () => {
    const response = await apiClient.get('/campaigns/assignable-officers');
    return response.data;
  },

  assignCampaign: async (id, assigned_to_id = null) => {
    const response = await apiClient.post(`/campaigns/${id}/assign`, { assigned_to_id });
    return response.data;
  },

  createCampaign: async (campaignData) => {
    const response = await apiClient.post('/campaigns', campaignData);
    return response.data;
  },

  updateCampaign: async (id, data) => {
    const response = await apiClient.put(`/campaigns/${id}`, data);
    return response.data;
  },

  deleteCampaign: async (id) => {
    const response = await apiClient.delete(`/campaigns/${id}`);
    return response.data;
  },

  sendCampaign: async (id) => {
    const response = await apiClient.post(`/campaigns/${id}/send`);
    return response.data;
  },

  cloneCampaign: async (id, new_title) => {
    const response = await apiClient.post(`/campaigns/${id}/clone`, { new_title });
    return response.data;
  },

  submitForReview: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/submit-review`, { notes });
    return response.data;
  },

  approveCampaign: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/approve`, { notes });
    return response.data;
  },

  rejectCampaign: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/reject`, { notes });
    return response.data;
  },

  approveContent: async (id, edited_text = '') => {
    const response = await apiClient.post(`/campaigns/${id}/content-review/approve`, { edited_text });
    return response.data;
  },

  rejectContent: async (id, rejection_reason = '') => {
    const response = await apiClient.post(`/campaigns/${id}/content-review/reject`, { rejection_reason });
    return response.data;
  },

  pauseCampaign: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/pause`, { notes });
    return response.data;
  },

  resumeCampaign: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/resume`, { notes });
    return response.data;
  },

  cancelCampaign: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/cancel`, { notes });
    return response.data;
  },

  scheduleCampaign: async (id, payload) => {
    const response = await apiClient.post(`/campaigns/${id}/schedule`, payload);
    return response.data;
  },

  cancelSchedule: async (id) => {
    const response = await apiClient.post(`/campaigns/${id}/cancel-schedule`);
    return response.data;
  },

  getAuditLogs: async (id) => {
    const response = await apiClient.get(`/campaigns/${id}/audit-logs`);
    return response.data;
  },

  markReadyToSend: async (id, notes = '') => {
    const response = await apiClient.post(`/campaigns/${id}/ready-to-send`, { notes });
    return response.data;
  },

  sendChannelEmail: async (payload) => {
    const response = await apiClient.post('/channels/email/send', payload);
    return response.data;
  },

  sendChannelSMS: async (payload) => {
    const response = await apiClient.post('/channels/sms/send', payload);
    return response.data;
  },

  sendChannelWhatsApp: async (payload) => {
    const response = await apiClient.post('/channels/whatsapp/send', payload);
    return response.data;
  },

  sendChannelPush: async (payload) => {
    const response = await apiClient.post('/channels/push/send', payload);
    return response.data;
  },

  sendChannelWeb: async (payload) => {
    const response = await apiClient.post('/channels/web/send', payload);
    return response.data;
  }
};
