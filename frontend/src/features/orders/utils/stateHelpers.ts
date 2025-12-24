import type { OrderState, TriggerType, StateTransition } from '../types';
import { STATE_CONFIG, KANBAN_COLUMNS } from './stateConfig';

/**
 * Get available transitions for a state
 */
export const getAvailableTransitions = (state: OrderState): StateTransition[] => {
  return STATE_CONFIG[state] || [];
};

/**
 * Check if a transition is valid from current state
 */
export const isValidTransition = (
  currentState: OrderState,
  trigger: TriggerType
): boolean => {
  const transitions = STATE_CONFIG[currentState];
  return transitions.some((t) => t.trigger === trigger);
};

/**
 * Get next state given a trigger
 */
export const getNextState = (
  currentState: OrderState,
  trigger: TriggerType
): OrderState | null => {
  const transition = STATE_CONFIG[currentState]?.find((t) => t.trigger === trigger);
  return transition?.nextState || null;
};

/**
 * Get Kanban column name for a state
 */
export const getKanbanColumn = (state: OrderState): string | null => {
  for (const [key, column] of Object.entries(KANBAN_COLUMNS)) {
    if (column.states.includes(state)) {
      return key;
    }
  }
  return null;
};
