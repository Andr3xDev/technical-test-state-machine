import type { FC } from 'react';
import { Card } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { TimelineItem } from './TimelineItem';
import type { OrderHistoryEntry } from '../types';

interface OrderTimelineProps {
  history: OrderHistoryEntry[];
}

/**
 * Order Timeline Component
 * Displays the chronological history of order state changes
 */
export const OrderTimeline: FC<OrderTimelineProps> = ({ history }) => {
  // Sort history by timestamp descending (most recent first)
  const sortedHistory = [...history].sort(
    (a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
  );

  return (
    <Card className="p-4 border">
      <h2 className="text-base font-semibold mb-4">Order History</h2>
      <ScrollArea className="h-[200px] pr-3">
        <div className="space-y-0">
          {sortedHistory.map((entry, index) => (
            <TimelineItem
              key={`${entry.timestamp}-${entry.trigger}`}
              entry={entry}
              isLast={index === sortedHistory.length - 1}
            />
          ))}
        </div>
      </ScrollArea>
    </Card>
  );
};
