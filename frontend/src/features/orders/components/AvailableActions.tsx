import type { FC } from 'react';
import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { useUpdateOrderStatus } from '../hooks/useOrders';
import { TRIGGER_LABELS } from '../utils/stateConfig';
import { Loader2 } from 'lucide-react';

interface AvailableActionsProps {
  orderId: string;
  currentState: string;
  availableTransitions: string[];
}

/**
 * Available Actions Component
 * Shows the possible state transitions available for the current order state
 */
export const AvailableActions: FC<AvailableActionsProps> = ({
  orderId,
  currentState,
  availableTransitions,
}) => {
  const [actor, setActor] = useState('');
  const [reason, setReason] = useState('');
  const { mutate: updateStatus, isPending } = useUpdateOrderStatus();

  const handleTransition = (trigger: string) => {
    // Validate actor is required
    if (!actor.trim()) {
      return; // Actor is required
    }

    const metadata: Record<string, unknown> = {};
    if (reason.trim()) {
      metadata.reason = reason;
    }

    updateStatus(
      {
        orderId,
        request: {
          event_type: trigger,
          actor: actor.trim(),
          metadata,
        },
      },
      {
        onSuccess: () => {
          // Clear reason on success, keep actor
          setReason('');
        },
      }
    );
  };

  const isTerminalState = availableTransitions.length === 0;
  const canExecuteAction = actor.trim().length > 0;

  return (
    <Card className="p-4 border">
      <h2 className="text-base font-semibold mb-4">Available Actions</h2>

      {isTerminalState ? (
        <div className="text-sm text-gray-500 text-center py-6">
          No actions available - terminal state
        </div>
      ) : (
        <div className="space-y-4">
          {/* Input fields */}
          <div className="grid grid-cols-1 md:grid-cols-[1fr_2fr] gap-3">
            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-medium text-gray-700">
                Actor <span className="text-red-500">*</span>
              </label>
              <Input
                placeholder="e.g., admin, user"
                value={actor}
                onChange={(e) => setActor(e.target.value)}
                disabled={isPending}
                className="text-sm"
                required
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-medium text-gray-700">Reason (optional)</label>
              <Input
                placeholder="e.g., Customer requested"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                disabled={isPending}
                className="text-sm"
              />
            </div>
          </div>

          {/* Action buttons */}
          <div>
            <h3 className="text-xs font-medium text-gray-700 mb-2">Select Action:</h3>
            <div className="flex flex-wrap gap-2">
              {availableTransitions.map((trigger) => (
                <Button
                  key={trigger}
                  onClick={() => handleTransition(trigger)}
                  disabled={isPending || !canExecuteAction}
                  variant="outline"
                  size="sm"
                  className="text-sm"
                >
                  {isPending && <Loader2 className="mr-2 h-3.5 w-3.5 animate-spin" />}
                  {TRIGGER_LABELS[trigger] || trigger}
                </Button>
              ))}
            </div>
            {!canExecuteAction && (
              <p className="text-xs text-red-500 mt-2">Actor is required to execute actions</p>
            )}
          </div>
        </div>
      )}
    </Card>
  );
};
