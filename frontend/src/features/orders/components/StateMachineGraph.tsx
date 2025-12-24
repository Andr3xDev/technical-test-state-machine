import type { FC } from 'react';
import { Card } from '@/components/ui/card';

interface StateMachineGraphProps {
  currentState: string;
}

/**
 * State Machine Graph Component
 * Visualizes the order state flow diagram
 */
export const StateMachineGraph: FC<StateMachineGraphProps> = ({ currentState }) => {
  return (
    <Card className="p-4 bg-blue-50 border-blue-200">
      <h2 className="text-base font-semibold mb-4">State Machine Graph</h2>
      <div className="flex items-center justify-center h-80 text-gray-500">
        <p>Visual Flow Diagram - Current State: {currentState}</p>
      </div>
    </Card>
  );
};
