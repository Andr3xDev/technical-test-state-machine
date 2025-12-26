import type { FC } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from '@/components/ui/tooltip';
import { ArrowLeft, Package } from 'lucide-react';
import { STATE_BADGE_VARIANT } from '../utils/stateConfig';

interface OrderDetailHeaderProps {
  orderId: string;
  status: string;
  amount: string;
  productCount: number;
  productIds: string[];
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
  productIds,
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
          <h1 className="text-2xl font-bold text-foreground">Order #{orderId}</h1>
          <div className="flex items-center gap-3 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <span className="text-muted-foreground">Amount:</span>
              <span>{formattedAmount}</span>
            </div>
            <span className="text-border">•</span>
            <TooltipProvider delayDuration={200}>
              <Tooltip>
                <TooltipTrigger asChild>
                  <div className="flex items-center gap-1.5 cursor-pointer hover:text-blue-600 transition-colors">
                    <Package className="h-3.5 w-3.5" />
                    <span>
                      {productCount} {productCount === 1 ? 'product' : 'products'}
                    </span>
                  </div>
                </TooltipTrigger>
                <TooltipContent side="bottom" className="max-w-xs">
                  <div className="text-xs">
                    <p className="font-semibold mb-1.5">Product IDs:</p>
                    <ul className="space-y-0.5">
                      {productIds.map((id, index) => (
                        <li key={index} className="font-mono">• {id}</li>
                      ))}
                    </ul>
                  </div>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
            <span className="text-border">•</span>
            <div className="flex items-center gap-2">
              <span className="text-muted-foreground">Status:</span>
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
