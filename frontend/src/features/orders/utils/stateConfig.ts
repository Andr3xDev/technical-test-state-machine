import type { 
  OrderState, 
  TriggerType, 
  StateConfig, 
  KanbanColumn,
  StateBadgeVariant,
  StateTransition
} from '../types';

/**
 * Complete state machine configuration
 * Defines all possible transitions for each state
 */
export const STATE_CONFIG: StateConfig = {
  Pending: [
    { 
      trigger: 'pendingBiometricalVerification', 
      label: 'Require Biometric Verification', 
      nextState: 'OnHold',
      variant: 'secondary',
      description: 'Put order on hold for biometric verification'
    },
    { 
      trigger: 'noVerificationNeeded', 
      label: 'Proceed to Payment', 
      nextState: 'PendingPayment',
      variant: 'default',
      description: 'Skip verification and proceed to payment'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  OnHold: [
    { 
      trigger: 'biometricalVerificationSuccessful', 
      label: 'Verification Successful', 
      nextState: 'PendingPayment',
      variant: 'default',
      description: 'Biometric verification passed successfully'
    },
    { 
      trigger: 'verificationFailed', 
      label: 'Verification Failed', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Biometric verification failed'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  PendingPayment: [
    { 
      trigger: 'paymentSuccessful', 
      label: 'Confirm Payment', 
      nextState: 'Confirmed',
      variant: 'default',
      description: 'Payment processed successfully'
    },
    { 
      trigger: 'paymentFailed', 
      label: 'Payment Failed', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Payment processing failed'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  Confirmed: [
    { 
      trigger: 'preparingShipment', 
      label: 'Start Processing', 
      nextState: 'Processing',
      variant: 'default',
      description: 'Begin preparing the shipment'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  Processing: [
    { 
      trigger: 'itemDispatched', 
      label: 'Mark as Shipped', 
      nextState: 'Shipped',
      variant: 'default',
      description: 'Item has been dispatched'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  Shipped: [
    { 
      trigger: 'itemReceivedByCustomer', 
      label: 'Confirm Delivery', 
      nextState: 'Delivered',
      variant: 'default',
      description: 'Customer received the item'
    },
    { 
      trigger: 'deliveryIssue', 
      label: 'Report Delivery Issue', 
      nextState: 'OnHold',
      variant: 'secondary',
      description: 'Problem with delivery detected'
    },
    { 
      trigger: 'orderCancelled', 
      label: 'Cancel Order', 
      nextState: 'Cancelled',
      variant: 'destructive',
      description: 'Cancel the order'
    },
  ],

  Delivered: [
    { 
      trigger: 'returnInitiatedByCustomer', 
      label: 'Initiate Return', 
      nextState: 'Returning',
      variant: 'secondary',
      description: 'Customer initiated a return'
    },
  ],

  Returning: [
    { 
      trigger: 'itemReceivedBack', 
      label: 'Confirm Item Received', 
      nextState: 'Returned',
      variant: 'default',
      description: 'Returned item received in warehouse'
    },
  ],

  Returned: [
    { 
      trigger: 'refundProcessed', 
      label: 'Process Refund', 
      nextState: 'Refunded',
      variant: 'default',
      description: 'Refund has been processed'
    },
  ],

  Refunded: [],
  
  Cancelled: [],
};

/**
 * Kanban Board columns configuration
 * Groups states by operational phases
 */
export const KANBAN_COLUMNS: Record<string, KanbanColumn> = {
  attention: {
    title: 'Requires Attention',
    states: ['Pending', 'OnHold', 'PendingPayment'],
    color: 'bg-yellow-50 dark:bg-yellow-950/20 border-yellow-200 dark:border-yellow-900'
  },
  logistics: {
    title: 'In Progress',
    states: ['Confirmed', 'Processing', 'Shipped', 'Returning'],
    color: 'bg-blue-50 dark:bg-blue-950/20 border-blue-200 dark:border-blue-900'
  },
  terminal: {
    title: 'Completed',
    states: ['Delivered', 'Returned', 'Refunded', 'Cancelled'],
    color: 'bg-gray-50 dark:bg-gray-950/20 border-gray-200 dark:border-gray-800'
  }
};

/**
 * Map of states to Badge variants for consistent styling
 */
export const STATE_BADGE_VARIANT: Record<OrderState, StateBadgeVariant> = {
  Pending: 'outline',
  OnHold: 'secondary',
  PendingPayment: 'secondary',
  Confirmed: 'default',
  Processing: 'default',
  Shipped: 'default',
  Delivered: 'default',
  Returning: 'secondary',
  Returned: 'outline',
  Refunded: 'default',
  Cancelled: 'destructive',
};

/**
 * Colors for state graph nodes
 */
export const STATE_COLORS: Record<OrderState, string> = {
  Pending: '#94a3b8',        // slate-400
  OnHold: '#fbbf24',         // amber-400
  PendingPayment: '#f59e0b', // amber-500
  Confirmed: '#3b82f6',      // blue-500
  Processing: '#2563eb',     // blue-600
  Shipped: '#8b5cf6',        // violet-500
  Delivered: '#10b981',      // emerald-500
  Returning: '#f97316',      // orange-500
  Returned: '#f97316',       // orange-500
  Refunded: '#22c55e',       // green-500
  Cancelled: '#ef4444',      // red-500
};

/**
 * Helper: Get available transitions for a state
 */
export const getAvailableTransitions = (state: OrderState): StateTransition[] => {
  return STATE_CONFIG[state] || [];
};

/**
 * Helper: Check if a transition is valid from current state
 */
export const isValidTransition = (
  currentState: OrderState, 
  trigger: TriggerType
): boolean => {
  const transitions = STATE_CONFIG[currentState];
  return transitions.some(t => t.trigger === trigger);
};

/**
 * Helper: Get next state given a trigger
 */
export const getNextState = (
  currentState: OrderState, 
  trigger: TriggerType
): OrderState | null => {
  const transition = STATE_CONFIG[currentState]?.find(t => t.trigger === trigger);
  return transition?.nextState || null;
};

/**
 * Helper: Get Kanban column name for a state
 */
export const getKanbanColumn = (state: OrderState): string | null => {
  for (const [key, column] of Object.entries(KANBAN_COLUMNS)) {
    if (column.states.includes(state)) {
      return key;
    }
  }
  return null;
};

/**
 * Helper: Human-readable labels for triggers
 */
export const TRIGGER_LABELS: Record<TriggerType, string> = {
  pendingBiometricalVerification: 'Pending Biometrical Verification',
  noVerificationNeeded: 'No Verification Needed',
  paymentFailed: 'Payment Failed',
  orderCancelled: 'Order Cancelled',
  biometricalVerificationSuccessful: 'Biometrical Verification Successful',
  verificationFailed: 'Verification Failed',
  paymentSuccessful: 'Payment Successful',
  preparingShipment: 'Preparing Shipment',
  itemDispatched: 'Item Dispatched',
  itemReceivedByCustomer: 'Item Received by Customer',
  deliveryIssue: 'Delivery Issue',
  returnInitiatedByCustomer: 'Return Initiated by Customer',
  itemReceivedBack: 'Item Received Back',
  refundProcessed: 'Refund Processed',
};

/**
 * Helper: Human-readable labels for states
 */
export const STATE_LABELS: Record<OrderState, string> = {
  Pending: 'Pending',
  OnHold: 'On Hold',
  PendingPayment: 'Pending Payment',
  Confirmed: 'Confirmed',
  Processing: 'Processing',
  Shipped: 'Shipped',
  Delivered: 'Delivered',
  Returning: 'Returning',
  Returned: 'Returned',
  Refunded: 'Refunded',
  Cancelled: 'Cancelled',
};
