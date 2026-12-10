import apiClient from './apiClient';

export const deliveryService = {
  getDeliveries: async (params) => {
    const response = await apiClient.get('/deliveries', { params });
    return response.data;
  },
  
  getDeliveriesSummary: async (params) => {
    const response = await apiClient.get('/deliveries/summary', { params });
    return response.data;
  },
  
  getCampaignDeliveries: async (campaignId, params) => {
    const response = await apiClient.get(`/deliveries/campaigns/${campaignId}/deliveries`, { params });
    return response.data;
  },
  
  getEngagementSummary: async (params) => {
    const response = await apiClient.get('/engagement/summary', { params });
    return response.data;
  },
  
  getCampaignEngagement: async (campaignId) => {
    const response = await apiClient.get(`/campaigns/${campaignId}/engagement`);
    return response.data;
  },
  
  getCampaignResponses: async (campaignId, params) => {
    const response = await apiClient.get(`/campaigns/${campaignId}/responses`, { params });
    return response.data;
  },
  
  getCampaignParticipation: async (campaignId, params) => {
    const response = await apiClient.get(`/campaigns/${campaignId}/participation`, { params });
    return response.data;
  }
};
