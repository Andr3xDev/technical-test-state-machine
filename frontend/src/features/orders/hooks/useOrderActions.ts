import { useMutation, useQueryClient } from '@tanstack/react-query';
import { orderService } from '../services/orderService';
import { QUERY_KEYS } from '@/lib/constants';

/**
 * Hook for order actions (update, delete)
 */
export const useOrderActions = () => {
  const queryClient = useQueryClient();

  /**
   * Mutation to update order status by applying a trigger
   */
  const updateStatus = useMutation({
    mutationFn: ({ id, event_type }: { id: string; event_type: string }) =>
      orderService.updateOrderStatus(id, { event_type }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDERS] });
    },
  });

  return {
    updateStatus,
  };
};
