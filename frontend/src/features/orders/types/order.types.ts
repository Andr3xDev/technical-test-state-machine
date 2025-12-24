import type { OrderState, TriggerType } from './state.types';

/**
 * Order history event entry
 */
export interface OrderHistoryEntry {
  timestamp: string;
  trigger: TriggerType;
  from_state: OrderState;
  to_state: OrderState;
  metadata?: Record<string, unknown>;
  actor: string;
}

/**
 * Main Order model
 */
export interface Order {
  order_id: string;
  status: OrderState;
  amount: string;
  product_ids: string[];
  created_at: string;
  updated_at: string;
  history: OrderHistoryEntry[];
}

/**
 * Filters for searching/filtering orders
 */
export interface OrderFilters {
  search: string;
  status: OrderState | 'all';
  sortBy: 'newest' | 'oldest' | 'amount-high' | 'amount-low';
}