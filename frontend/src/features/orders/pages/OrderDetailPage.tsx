import { useParams, useNavigate } from 'react-router-dom';
import { useOrder, useAvailableTransitions } from '../hooks/useOrders';
import {
  OrderDetailHeader,
  StateMachineGraph,
  OrderTimeline,
  AvailableActions,
} from '../components';
import { ArrowLeft } from 'lucide-react';
import { Button } from '@/components/ui/button';

/**
 * Order detail page component
 * Displays comprehensive information about a single order
 * Accessed via /orders/:orderId route
 */
export const OrderDetailPage = () => {
  const { orderId } = useParams<{ orderId: string }>();
  const navigate = useNavigate();
  const { data: order, isLoading, error } = useOrder(orderId!);
  const { data: transitions } = useAvailableTransitions(orderId!);

  const handleBack = () => {
    navigate('/orders?view=list');
  };

  if (isLoading) {
    return (
      <div className="container mx-auto p-8">
        <div className="animate-pulse h-12 w-1/3 bg-gray-200 rounded" />
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="container mx-auto p-8">
        <Button onClick={handleBack} variant="outline">
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to orders list
        </Button>
        <div className="mt-8 text-destructive font-semibold text-lg">Order not found or failed to load.</div>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-4 mt-2 max-w-7xl">
      <OrderDetailHeader
        orderId={order.order_id}
        productIds={order.product_ids}
        status={order.status}
        amount={order.amount}
        productCount={order.product_ids.length}
        onBack={handleBack}
      />

      {/* Main content grid */}
      <div className="grid grid-cols-1 lg:grid-cols-[2fr_1fr] gap-4 mb-4">
        <StateMachineGraph
          currentState={order.status}
          history={order.history}
          nextStates={
            transitions?.available_triggers
              .map((trigger) => {
                // Map triggers to their resulting states
                const transitionMap: Record<string, string> = {
                  verify_biometric: 'OnHold',
                  no_verification_needed: 'PendingPayment',
                  payment_success: 'Confirmed',
                  prepare_shipment: 'Processing',
                  dispatch_item: 'Shipped',
                  deliver_item: 'Delivered',
                  initiate_return: 'Returning',
                  receive_return: 'Returned',
                  process_refund: 'Refunded',
                  verification_success: 'PendingPayment',
                  verification_failed: 'Cancelled',
                  payment_failed: 'Cancelled',
                  delivery_issue: 'OnHold',
                  cancel_order: 'Cancelled',
                };
                return transitionMap[trigger];
              })
              .filter((state): state is string => !!state) || []
          }
        />
        <OrderTimeline history={order.history} />
      </div>

      {/* Available actions - full width */}
      <AvailableActions
        orderId={order.order_id}
        currentState={order.status}
        availableTransitions={transitions?.available_triggers || []}
      />
    </div>
  );
};
