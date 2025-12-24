import type { FC } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft } from 'lucide-react';
import { STATE_BADGE_VARIANT } from '../utils/stateConfig';

interface OrderDetailHeaderProps {
  orderId: string;
  status: string;
  onBack: () => void;
}

/**
 * Header for the order detail page
 * Shows back button, order id, and status
 */
export const OrderDetailHeader: FC<OrderDetailHeaderProps> = ({ orderId, status, onBack }) => (
  <div className="flex items-center justify-between mb-5">
    <div className="flex items-center gap-14">
      <Button
        onClick={onBack}
        variant="secondary"
        className="px-4 py-1.5 text-sm rounded-full flex items-center gap-2"
      >
        <ArrowLeft className="h-4 w-4" />
        Back
      </Button>
      <h1 className="text-2xl font-bold">Order #{orderId}</h1>
    </div>
    <Badge
      variant={STATE_BADGE_VARIANT[status as keyof typeof STATE_BADGE_VARIANT]}
      className="text-base px-4 py-1.5 h-auto min-w-[90px] flex items-center justify-center font-semibold ml-4"
    >
      {status}
    </Badge>
  </div>
);
