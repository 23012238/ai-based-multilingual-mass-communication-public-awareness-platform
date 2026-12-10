import apiClient from './apiClient';

export const authService = {
  login: async (email, password, role) => {
    const response = await apiClient.post('/auth/login', { email, password, role });
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  register: async (userData) => {
    const response = await apiClient.post('/auth/register', userData);
    return response.data;
  },

  initiateRegister: async (registrationData) => {
    const response = await apiClient.post('/auth/register/initiate', registrationData);
    return response.data;
  },

  verifyRegister: async (email, code) => {
    const response = await apiClient.post('/auth/register/verify', { email, code });
    return response.data;
  },

  resendRegisterCode: async (email) => {
    const response = await apiClient.post('/auth/register/resend-code', { email });
    return response.data;
  },

  getRegisterStatus: async (email) => {
    const response = await apiClient.get('/auth/register/status', { params: { email } });
    return response.data;
  },

  getCurrentUser: async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },

  forgotPassword: async (email) => {
    const response = await apiClient.post('/auth/forgot-password', { email });
    return response.data;
  },

  verifyResetCode: async (email, code) => {
    const response = await apiClient.post('/auth/verify-reset-code', { email, code });
    return response.data;
  },

  resendResetCode: async (email) => {
    const response = await apiClient.post('/auth/resend-reset-code', { email });
    return response.data;
  },

  resetPassword: async (email, newPassword, confirmPassword) => {
    const response = await apiClient.post('/auth/reset-password', {
      email,
      newPassword,
      confirmPassword
    });
    return response.data;
  },
};
