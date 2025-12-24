import { useQuery } from '@tanstack/react-query';
import { orderService } from '../services/orderService';
import { QUERY_KEYS } from '@/lib/constants';

/**
 * Hook to fetch the list of orders
 * Uses React Query for caching and state management
 */
export const useOrders = () => {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDERS],
    queryFn: () => orderService.getOrders(),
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
