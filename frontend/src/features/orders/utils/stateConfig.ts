import type { 
  OrderState, 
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
 * Get available transitions for a state
 */
export const getAvailableTransitions = (state: OrderState): StateTransition[] => {
  return STATE_CONFIG[state] || [];
};

/**
 * Human-readable labels for triggers (snake_case from backend)
 */
export const TRIGGER_LABELS: Record<string, string> = {
  verify_biometric: 'Pending Biometrical Verification',
  no_verification_needed: 'No Verification Needed',
  payment_failed: 'Payment Failed',
  cancel_order: 'Order Cancelled',
  verification_success: 'Biometrical Verification Successful',
  verification_failed: 'Verification Failed',
  payment_success: 'Payment Successful',
  prepare_shipment: 'Preparing Shipment',
  dispatch_item: 'Item Dispatched',
  deliver_item: 'Item Received by Customer',
  delivery_issue: 'Delivery Issue',
  initiate_return: 'Return Initiated by Customer',
  receive_return: 'Item Received Back',
  process_refund: 'Refund Processed',
};

/**
 * Human-readable labels for states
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
