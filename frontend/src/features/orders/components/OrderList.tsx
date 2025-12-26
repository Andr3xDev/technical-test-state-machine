import { useNavigate } from 'react-router-dom';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Button } from '@/components/ui/button';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { useOrders } from '../hooks/useOrders';
import { STATE_BADGE_VARIANT, STATE_LABELS } from '../utils/stateConfig';
import type { OrderFilters } from '../types';

interface OrderListProps {
  filters?: OrderFilters;
  page: number;
  onPageChange: (page: number) => void;
}

/**
 * Order List Component
 * 
 * Displays orders in a table format with pagination controls.
 * Shows order details including ID, products, status, dates, and amount.

 * @param filters - Optional filters for order queries
 * @param page - Current page number (1-indexed)
 * @param onPageChange - Callback when page changes
 */
export const OrderList = ({ filters, page, onPageChange }: OrderListProps) => {
  const navigate = useNavigate();
  const { data: orders, isLoading, error, isFetching } = useOrders(filters);

  const handleOrderClick = (orderId: string) => {
    navigate(`/orders/${orderId}`);
  };

  const limit = 10;
  const totalOrders = orders?.length || 0;
  const hasNextPage = totalOrders === limit;
  const hasPrevPage = page > 1;

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12 text-muted-foreground">
        Loading orders...
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center py-12 text-destructive">
        Error loading orders
      </div>
    );
  }

  if (!orders || orders.length === 0) {
    return (
      <div className="flex items-center justify-center py-12 text-muted-foreground">
        No orders found
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <div className="text-sm text-muted-foreground">
          Showing {totalOrders} orders {isFetching && <span className="text-xs">(loading...)</span>}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">
            Page {page}
          </span>
          <div className="flex gap-1">
            <Button
              variant="outline"
              size="sm"
              onClick={() => onPageChange(page - 1)}
              disabled={!hasPrevPage || isFetching}
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => onPageChange(page + 1)}
              disabled={!hasNextPage || isFetching}
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>

      <div className={`border rounded-lg ${isFetching ? 'opacity-60' : ''}`}>
        <div className="grid grid-cols-[3fr_1fr_1.3fr_0.9fr_0.9fr_0.9fr] gap-3 p-3 bg-muted/50 font-medium text-xs">
          <div>Order ID</div>
          <div>Products</div>
          <div>Status</div>
          <div>Created</div>
          <div>Updated</div>
          <div className="text-right">Amount</div>
        </div>
      
      <Separator />

      {/* Table rows */}
      {orders.map((order, index) => (
        <div key={order.order_id}>
          <div 
            className="grid grid-cols-[3fr_1fr_1.3fr_0.9fr_0.9fr_0.9fr] gap-3 p-3 hover:bg-muted/50 cursor-pointer transition-colors"
            onClick={() => handleOrderClick(order.order_id)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                handleOrderClick(order.order_id);
              }
            }}
          >
            <div className="font-medium text-sm">{order.order_id}</div>
            <div className="text-muted-foreground text-sm">
              {order.product_ids.length} {order.product_ids.length === 1 ? 'product' : 'products'}
            </div>
            <div>
              <Badge variant={STATE_BADGE_VARIANT[order.status]} className="text-xs px-2 py-0.5">
                {STATE_LABELS[order.status]}
              </Badge>
            </div>
            <div className="text-muted-foreground text-xs">
              {new Date(order.created_at).toLocaleDateString('en-US')}
            </div>
            <div className="text-muted-foreground text-xs">
              {new Date(order.updated_at).toLocaleDateString('en-US')}
            </div>
            <div className="text-right font-medium text-sm">
              ${parseFloat(order.amount).toFixed(2)}
            </div>
          </div>
          {index < orders.length - 1 && <Separator />}
        </div>
      ))}
      </div>
    </div>
  );
};
