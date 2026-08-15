import axios from 'axios';

const API_BASE = '/api';

export const checkHealth = async () => {
  const response = await axios.get(`${API_BASE}/health`);
  return response.data;
};

export const uploadAudioSubmission = async (formData) => {
  const response = await axios.post(`${API_BASE}/audio/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const fetchSubmissions = async () => {
  const response = await axios.get(`${API_BASE}/audio/submissions`);
  return response.data;
};
