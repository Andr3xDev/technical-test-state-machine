import { useParams, useNavigate } from 'react-router-dom';
import { useOrder } from '../hooks/useOrders';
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
        status={order.status}
        amount={order.amount}
        productCount={order.product_ids.length}
        onBack={handleBack}
      />

      {/* Main content grid */}
      <div className="grid grid-cols-1 lg:grid-cols-[2fr_1fr] gap-4 mb-4">
        <StateMachineGraph currentState={order.status} />
        <OrderTimeline history={order.history} />
      </div>

      {/* Available actions - full width */}
      <AvailableActions currentState={order.status} availableTransitions={[]} />
    </div>
  );
};
