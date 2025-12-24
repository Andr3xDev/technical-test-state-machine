/**
 * Constants for application-wide configuration
 */

/**
 * Default view mode for orders page
 */
export const DEFAULT_VIEW_MODE = 'list' as const;

/**
 * API configuration
 */
export const API_CONFIG = {
  TIMEOUT: 10000,
  BASE_URL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
} as const;

/**
 * Query keys for React Query
 */
export const QUERY_KEYS = {
  ORDERS: 'orders',
  ORDER: 'order',
} as const;
