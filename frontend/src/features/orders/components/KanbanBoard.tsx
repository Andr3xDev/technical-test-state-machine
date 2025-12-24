import { useNavigate } from 'react-router-dom';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { useOrders } from '../hooks/useOrders';
import { KANBAN_COLUMNS } from '../utils/stateConfig';
import type { OrderState } from '../types';

export const KanbanBoard = () => {
  const navigate = useNavigate();
  const { data: orders, isLoading, error } = useOrders();

  const handleOrderClick = (orderId: string) => {
    navigate(`/orders/${orderId}`);
  };

  const getOrdersByStates = (states: OrderState[]) => {
    return orders?.filter(order => states.includes(order.status)) || [];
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
                  className="cursor-pointer hover:shadow-md transition-shadow"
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
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm">{order.order_id}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-xs text-muted-foreground">
                      {order.product_ids.length} {order.product_ids.length === 1 ? 'product' : 'products'}
                    </p>
                    <p className="text-xs text-muted-foreground mt-1.5">
                      ${parseFloat(order.amount).toFixed(2)}
                    </p>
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
