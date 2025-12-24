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
    mutationFn: ({ id, trigger }: { id: string; trigger: string }) =>
      orderService.updateOrderStatus(id, { trigger }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDERS] });
    },
  });

  return {
    updateStatus,
  };
};
