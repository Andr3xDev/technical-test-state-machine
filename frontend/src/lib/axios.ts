import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Response interceptor for global error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Log errors for debugging
    if (error.response?.status === 500) {
      console.error('Server error:', error.message);
    }
    
    if (error.response?.status === 404) {
      console.error('Resource not found:', error.config?.url);
    }

    if (error.code === 'ERR_NETWORK') {
      console.error('Network error: Unable to connect to backend at', API_BASE_URL);
    }
    
    return Promise.reject(error);
  }
);

