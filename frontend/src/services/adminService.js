import apiClient from './apiClient';

export const adminService = {
  // Users
  getUsers: async (params) => {
    const response = await apiClient.get('/users/', { params });
    return response.data;
  },
  getUserById: async (id) => {
    const response = await apiClient.get(`/users/${id}`);
    return response.data;
  },
  createUser: async (data) => {
    const response = await apiClient.post('/users/', data);
    return response.data;
  },
  updateUser: async (id, data) => {
    const response = await apiClient.put(`/users/${id}`, data);
    return response.data;
  },

  // Roles
  getRoles: async () => {
    const response = await apiClient.get('/roles/');
    return response.data;
  },
  getRoleById: async (id) => {
    const response = await apiClient.get(`/roles/${id}`);
    return response.data;
  },
  createRole: async (data) => {
    const response = await apiClient.post('/roles/', data);
    return response.data;
  },
  updateRole: async (id, data) => {
    const response = await apiClient.put(`/roles/${id}`, data);
    return response.data;
  },

  // Organizations
  getOrganizations: async () => {
    const response = await apiClient.get('/organizations/');
    return response.data;
  },
  getOrganizationById: async (id) => {
    const response = await apiClient.get(`/organizations/${id}`);
    return response.data;
  },
  createOrganization: async (data) => {
    const response = await apiClient.post('/organizations/', data);
    return response.data;
  },
  updateOrganization: async (id, data) => {
    const response = await apiClient.put(`/organizations/${id}`, data);
    return response.data;
  },
};
