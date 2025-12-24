import type { FC } from 'react';
import { Card } from '@/components/ui/card';

interface OrderTimelineProps {
  history: Array<{
    timestamp: string;
    from_state: string;
    to_state: string;
    trigger: string;
    actor: string;
  }>;
}

/**
 * Order Timeline Component
 * Displays the chronological history of order state changes
 */
export const OrderTimeline: FC<OrderTimelineProps> = ({ history }) => {
  return (
    <Card className="p-6 bg-green-50 border-green-200">
      <h2 className="text-lg font-semibold mb-4">Order Timeline</h2>
      <div className="flex items-center justify-center h-64 text-gray-500">
        <p>Order history events ({history.length} events)</p>
      </div>
    </Card>
  );
};
