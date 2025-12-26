import { apiClient } from '@/lib/axios';
import type { Order, OrderFilters, AvailableTransitions } from '../types';

/**
 * Request body for updating order status
 */
export interface UpdateOrderStatusRequest {
  event_type: string;
  actor?: string;
  metadata?: Record<string, unknown>;
}

/**
 * Service to manage order operations
 */
export const orderService = {
  /**
   * Get list of orders with optional filters
   */
  getOrders: async (filters?: OrderFilters): Promise<Order[]> => {
    const params = new URLSearchParams();
    
    if (filters?.order_id_contains) {
      params.append('order_id_contains', filters.order_id_contains);
    }
    
    if (filters?.status) {
      params.append('status', filters.status);
    }
    
    if (filters?.date_from) {
      params.append('date_from', filters.date_from);
    }
    
    if (filters?.date_to) {
      params.append('date_to', filters.date_to);
    }
    
    if (filters?.sort_by_date) {
      params.append('sort_by_date', filters.sort_by_date);
    }
    
    if (filters?.limit) {
      params.append('limit', filters.limit.toString());
    }

    if (filters?.offset !== undefined) {
      params.append('offset', filters.offset.toString());
    }

    const url = params.toString() ? `/orders?${params.toString()}` : '/orders';
    const { data } = await apiClient.get<Order[]>(url);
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
   * Get available transitions for an order
   */
  getAvailableTransitions: async (id: string): Promise<AvailableTransitions> => {
    const { data } = await apiClient.get<AvailableTransitions>(
      `/orders/${id}/available-transitions`
    );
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
