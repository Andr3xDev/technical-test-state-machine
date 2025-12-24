/**
 * Possible order states
 */
export type OrderState = 
  | 'Pending'
  | 'OnHold'
  | 'PendingPayment'
  | 'Confirmed'
  | 'Processing'
  | 'Shipped'
  | 'Delivered'
  | 'Returning'
  | 'Returned'
  | 'Refunded'
  | 'Cancelled';

/**
 * Triggers that cause state transitions
 */
export type TriggerType = 
  | 'pendingBiometricalVerification'
  | 'noVerificationNeeded'
  | 'paymentFailed'
  | 'orderCancelled'
  | 'biometricalVerificationSuccessful'
  | 'verificationFailed'
  | 'paymentSuccessful'
  | 'preparingShipment'
  | 'itemDispatched'
  | 'itemReceivedByCustomer'
  | 'deliveryIssue'
  | 'returnInitiatedByCustomer'
  | 'itemReceivedBack'
  | 'refundProcessed';

/**
 * Configuration for a state transition
 */
export interface StateTransition {
  trigger: TriggerType;
  label: string;
  nextState: OrderState;
  variant?: 'default' | 'destructive' | 'secondary';
  description?: string;
}

/**
 * Map of state → available transitions
 */
export type StateConfig = Record<OrderState, StateTransition[]>;

/**
 * Kanban column definition
 */
export interface KanbanColumn {
  title: string;
  states: OrderState[];
  color: string;
}

/**
 * Badge variant based on state
 */
export type StateBadgeVariant = 'default' | 'secondary' | 'destructive' | 'outline';