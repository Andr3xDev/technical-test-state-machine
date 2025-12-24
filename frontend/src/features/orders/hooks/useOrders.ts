import { useQuery } from '@tanstack/react-query';
import { orderService } from '../services/orderService';
import { QUERY_KEYS } from '@/lib/constants';
import type { OrderFilters } from '../types';

/**
 * Hook to fetch the list of orders with optional filters
 * Uses React Query for caching and state management
 */
export const useOrders = (filters?: OrderFilters) => {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDERS, filters],
    queryFn: () => orderService.getOrders(filters),
  });
};

/**
 * Hook to fetch a specific order by ID
 */
export const useOrder = (id: string) => {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDER, id],
    queryFn: () => orderService.getOrderById(id),
    enabled: !!id,
  });
};
