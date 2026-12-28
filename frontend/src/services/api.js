import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

export const api = {
  getHealth: async () => {
    const response = await client.get('/health');
    return response.data;
  },
  getStats: async () => {
    const response = await client.get('/stats');
    return response.data;
  },
  getAnalytics: async () => {
    const response = await client.get('/analytics');
    return response.data;
  },
  getSecurities: async (search = '') => {
    const params = search.trim() ? { search: search.trim() } : undefined;
    const response = await client.get('/securities', { params });
    return response.data;
  },
  getSecurityHistory: async (securityId) => {
    const response = await client.get(`/securities/${encodeURIComponent(securityId)}/history`);
    return response.data;
  },
  syncETL: async () => {
    const response = await client.post('/etl/sync');
    return response.data;
  },
  getLogs: async (limit = 30) => {
    const response = await client.get('/logs', { params: { limit } });
    return response.data;
  },
  downloadExport: async () => {
    const response = await client.get('/export', { responseType: 'blob' });
    const disposition = response.headers['content-disposition'] || '';
    const match = disposition.match(/filename="?([^"]+)"?/i);
    const filename = match ? match[1] : 'Credit_Rating_Report.xlsx';

    const blobUrl = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = blobUrl;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(blobUrl);
  },
};
