import type { FC } from 'react';
import { Card } from '@/components/ui/card';

interface AvailableActionsProps {
  currentState: string;
  availableTransitions: string[];
}

/**
 * Available Actions Component
 * Shows the possible state transitions available for the current order state
 */
export const AvailableActions: FC<AvailableActionsProps> = ({
  currentState,
  availableTransitions,
}) => {
  return (
    <Card className="p-6 bg-amber-50 border-amber-200">
      <h2 className="text-lg font-semibold mb-4">Available Actions</h2>
      <div className="flex items-center justify-center h-32 text-gray-500">
        <p>
          {availableTransitions.length > 0
            ? `${availableTransitions.length} actions available`
            : 'No actions - terminal state'}
        </p>
      </div>
    </Card>
  );
};
