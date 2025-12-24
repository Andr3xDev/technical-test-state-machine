import { apiClient } from '@/lib/axios';
import type { Order } from '../types';

/**
 * Request body for updating order status
 */
export interface UpdateOrderStatusRequest {
  trigger: string;
}

/**
 * Service to manage order operations
 */
export const orderService = {
  /**
   * Get list of orders
   */
  getOrders: async (): Promise<Order[]> => {
    const { data } = await apiClient.get<Order[]>('/orders');
    return data;
  },

  /**
   * Get a specific order by ID
   */
  getOrderById: async (id: string): Promise<Order> => {
    const { data } = await apiClient.get<Order>(`/orders/${id}`);
    return data;
  },

  /**
   * Update order status by applying a trigger
   */
  updateOrderStatus: async (
    id: string, 
    request: UpdateOrderStatusRequest
  ): Promise<Order> => {
    const { data } = await apiClient.patch<Order>(
      `/orders/${id}/status`,
      request
    );
    return data;
  },

  /**
   * Delete an order
   */
  deleteOrder: async (id: string): Promise<void> => {
    await apiClient.delete(`/orders/${id}`);
  },
};
