import { useQuery } from '@tanstack/react-query';
import { orderService } from '../services/orderService';

/**
 * Hook to fetch the list of orders
 * Uses React Query for caching and state management
 */
export const useOrders = () => {
  return useQuery({
    queryKey: ['orders'],
    queryFn: () => orderService.getOrders(),
  });
};

/**
 * Hook to fetch a specific order by ID
 */
export const useOrder = (id: string) => {
  return useQuery({
    queryKey: ['order', id],
    queryFn: () => orderService.getOrderById(id),
    enabled: !!id,
  });
};
