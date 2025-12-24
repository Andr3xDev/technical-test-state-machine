import { useNavigate } from 'react-router-dom';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Package, Calendar, DollarSign } from 'lucide-react';
import { useOrders } from '../hooks/useOrders';
import { KANBAN_COLUMNS, STATE_BADGE_VARIANT } from '../utils/stateConfig';
import type { OrderState, OrderFilters } from '../types';

interface KanbanBoardProps {
  filters?: OrderFilters;
}

export const KanbanBoard = ({ filters }: KanbanBoardProps) => {
  const navigate = useNavigate();
  const { data: orders, isLoading, error } = useOrders(filters);

  const handleOrderClick = (orderId: string) => {
    navigate(`/orders/${orderId}`);
  };

  const getOrdersByStates = (states: OrderState[]) => {
    return orders?.filter(order => states.includes(order.status)) || [];
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  const formatAmount = (amount: string) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(parseFloat(amount));
  };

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

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
      {Object.entries(KANBAN_COLUMNS).map(([key, column]) => {
        const columnOrders = getOrdersByStates(column.states);
        
        return (
          <div key={key} className="space-y-2.5">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-base">{column.title}</h3>
              <Badge variant="secondary">
                {columnOrders.length}
              </Badge>
            </div>
            
            <div className="space-y-2">
              {columnOrders.map(order => (
                <Card 
                  key={order.order_id}
                  className="cursor-pointer hover:shadow-md transition-shadow border-l-4"
                  style={{
                    borderLeftColor: STATE_BADGE_VARIANT[order.status as keyof typeof STATE_BADGE_VARIANT] === 'default' 
                      ? '#3b82f6' 
                      : STATE_BADGE_VARIANT[order.status as keyof typeof STATE_BADGE_VARIANT] === 'success'
                      ? '#22c55e'
                      : STATE_BADGE_VARIANT[order.status as keyof typeof STATE_BADGE_VARIANT] === 'destructive'
                      ? '#ef4444'
                      : '#eab308'
                  }}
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
                  <CardHeader className="pb-0.5 pt-1 px-2">
                    <CardTitle className="text-xs font-semibold text-gray-900 truncate mb-0.5">
                      {order.order_id}
                    </CardTitle>
                    <Badge 
                      variant={STATE_BADGE_VARIANT[order.status as keyof typeof STATE_BADGE_VARIANT]}
                      className="text-xs w-fit py-0 h-4 px-1.5"
                    >
                      {order.status}
                    </Badge>
                  </CardHeader>
                  <CardContent className="pb-1 px-2 pt-0">
                    <div className="space-y-0.5">
                      {/* Amount & Products in same line */}
                      <div className="flex items-center gap-2">
                        <div className="flex items-center gap-0.5 text-xs font-semibold text-gray-900">
                          <DollarSign className="h-2.5 w-2.5 text-green-600" />
                          <span>{formatAmount(order.amount)}</span>
                        </div>
                        <div className="flex items-center gap-0.5 text-xs text-gray-600">
                          <Package className="h-2.5 w-2.5 text-blue-600" />
                          <span>
                            {order.product_ids.length} {order.product_ids.length === 1 ? 'product' : 'products'}
                          </span>
                        </div>
                      </div>

                      {/* Date */}
                      <div className="flex items-center gap-0.5 text-xs text-gray-500">
                        <Calendar className="h-2.5 w-2.5 text-gray-400" />
                        <span className="font-medium">Updated:</span>
                        <span>{formatDate(order.updated_at)}</span>
                      </div>

                      {/* History count */}
                      {order.history && order.history.length > 0 && (
                        <div className="pt-0.5 border-t border-gray-100">
                          <span className="text-xs text-gray-500">
                            {order.history.length} {order.history.length === 1 ? 'transition' : 'transitions'}
                          </span>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
              
              {columnOrders.length === 0 && (
                <Card className="border-dashed">
                  <CardContent className="pt-4 pb-4">
                    <p className="text-xs text-muted-foreground text-center">
                      No orders
                    </p>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};
