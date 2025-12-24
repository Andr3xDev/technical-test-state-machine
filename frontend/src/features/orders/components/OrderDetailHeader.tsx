import type { FC } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Package } from 'lucide-react';
import { STATE_BADGE_VARIANT } from '../utils/stateConfig';

interface OrderDetailHeaderProps {
  orderId: string;
  status: string;
  amount: string;
  productCount: number;
  onBack: () => void;
}

/**
 * Header for the order detail page
 * Shows back button, order id, status, amount and product count
 */
export const OrderDetailHeader: FC<OrderDetailHeaderProps> = ({
  orderId,
  status,
  amount,
  productCount,
  onBack,
}) => {
  const formattedAmount = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(parseFloat(amount));

  return (
    <div className="border-b pb-4 mb-4">
      <div className="flex items-center gap-3 mb-3">
        <Button
          onClick={onBack}
          variant="ghost"
          size="sm"
          className="px-2.5 py-1.5 text-sm hover:bg-blue-50 hover:text-blue-600 flex items-center gap-2"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Orders
        </Button>
      </div>

      <div className="flex items-center justify-between">
        <div className="space-y-3">
          <h1 className="text-2xl font-bold text-gray-900">Order #{orderId}</h1>
          <div className="flex items-center gap-3 text-sm text-gray-600">
            <div className="flex items-center gap-2">
              <span className="text-gray-500">Amount:</span>
              <span>{formattedAmount}</span>
            </div>
            <span className="text-gray-300">•</span>
            <div className="flex items-center gap-1.5">
              <Package className="h-3.5 w-3.5" />
              <span>
                {productCount} {productCount === 1 ? 'product' : 'products'}
              </span>
            </div>
            <span className="text-gray-300">•</span>
            <div className="flex items-center gap-2">
              <span className="text-gray-500">Status:</span>
              <Badge
                variant={STATE_BADGE_VARIANT[status as keyof typeof STATE_BADGE_VARIANT]}
                className="px-2.5 py-0.5 h-auto text-xs"
              >
                {status}
              </Badge>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
