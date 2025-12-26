import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { orderService } from '../services/orderService';
import type { UpdateOrderStatusRequest } from '../services/orderService';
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
    placeholderData: (previousData) => previousData, // Keep previous data while loading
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

/**
 * Hook to fetch available transitions for an order
 */
export const useAvailableTransitions = (orderId: string) => {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDER, orderId, 'transitions'],
    queryFn: () => orderService.getAvailableTransitions(orderId),
    enabled: !!orderId,
  });
};

/**
 * Hook to update order status with mutation
 */
export const useUpdateOrderStatus = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ orderId, request }: { orderId: string; request: UpdateOrderStatusRequest }) =>
      orderService.updateOrderStatus(orderId, request),
    onSuccess: (data) => {
      // Invalidate queries to refetch updated data
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDER, data.order_id] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDERS] });
    },
  });
};
