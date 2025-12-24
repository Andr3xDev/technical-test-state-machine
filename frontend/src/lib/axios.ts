import axios from 'axios';
import { API_CONFIG } from './constants';

export const apiClient = axios.create({
  baseURL: `${API_CONFIG.BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: API_CONFIG.TIMEOUT,
});

/**
 * Response interceptor for global error handling
 */
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 500) {
      console.error('Server error:', error.message);
    }
    
    if (error.response?.status === 404) {
      console.error('Resource not found:', error.config?.url);
    }

    if (error.code === 'ERR_NETWORK') {
      console.error('Network error: Unable to connect to backend at', API_CONFIG.BASE_URL);
    }
    
    return Promise.reject(error);
  }
);

