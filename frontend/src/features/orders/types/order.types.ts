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
 * Sort order for date
 */
export type SortOrder = 'asc' | 'desc';

/**
 * Filters for searching & filtering orders
 */
export interface OrderFilters {
  order_id_contains?: string;
  status?: OrderState;
  date_from?: string; // YYYY-MM-DD
  date_to?: string; // YYYY-MM-DD
  sort_by_date?: SortOrder;
  limit?: number;
  offset?: number;
}

/**
 * Available transitions for an order
 */
export interface AvailableTransitions {
  order_id: string;
  current_status: OrderState;
  available_triggers: string[];
}