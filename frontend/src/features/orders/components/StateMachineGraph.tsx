import type { FC } from 'react';
import { useEffect, useState } from 'react';
import { Card } from '@/components/ui/card';
import type { OrderHistoryEntry } from '../types';
import { STATE_LABELS, STATE_CONFIG } from '../utils/stateConfig';

interface StateMachineGraphProps {
  currentState: string;
  history: OrderHistoryEntry[];
  nextStates: string[];
}

interface TreeNode {
  state: string;
  isTaken: boolean;
  isAlternative: boolean;
  isCurrent: boolean;
  isPossible: boolean;
  level: number;
  x: number;
  y: number;
  parentX?: number;
  parentY?: number;
}

/**
 * State Machine Graph Component
 * 
 * Visualizes order state transitions as an interactive decision tree using SVG.
 * Shows the path taken, current state, possible next states, and skipped alternatives.
 * 
 * @param currentState - The current order state
 * @param history - Array of state transition history entries
 * @param nextStates - Available next states from current position
 */
export const StateMachineGraph: FC<StateMachineGraphProps> = ({
  currentState,
  history,
  nextStates,
}) => {
  const NODE_WIDTH = 140;
  const NODE_HEIGHT = 50;
  const LEVEL_HEIGHT = 120;
  const NODE_SPACING = 60;

  const [isDark, setIsDark] = useState(false);
  
  useEffect(() => {
    // Detect and sync with current theme
    const checkTheme = () => {
      setIsDark(document.documentElement.classList.contains('dark'));
    };
    
    checkTheme();
    
    // Watch for theme changes using MutationObserver
    const observer = new MutationObserver(checkTheme);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['class'],
    });
    
    return () => observer.disconnect();
  }, []);

  /**
   * Builds a decision tree structure from order history
   * 
   * Creates nodes for:
   * - Initial state
   * - Each transition in history with alternatives
   * - Possible next states from current position
   * 
   * @returns Array of positioned tree nodes
   */
  const buildDecisionTree = (): TreeNode[] => {
    const nodes: TreeNode[] = [];
    
    // Start with initial state
    const initialState = history.length > 0 ? history[0].from_state : currentState;
    nodes.push({
      state: initialState,
      isTaken: true,
      isAlternative: false,
      isCurrent: initialState === currentState && history.length === 0,
      isPossible: false,
      level: 0,
      x: 200,
      y: 40,
    });

    const takenNodeX = 200;

    // Build tree from history
    history.forEach((entry, index) => {
      const level = index + 1;
      const fromState = entry.from_state;
      
      // Get all possible transitions from metadata (if available) or fallback to STATE_CONFIG
      const availableStatesFromHistory = (entry.metadata?.available_states as string[]) || [];
      const transitions = STATE_CONFIG[fromState as keyof typeof STATE_CONFIG] || [];
      const parentNode = nodes[nodes.length - 1];
      
      // Get alternative states (not taken)
      const alternatives = availableStatesFromHistory.length > 0
        ? availableStatesFromHistory.filter(state => state !== entry.to_state)
        : transitions.filter(t => t.nextState !== entry.to_state).map(t => t.nextState);
      
      let altIndex = 0;

      // Add alternatives (branching paths not taken)
      alternatives.forEach((altState) => {
        const offset = (altIndex - alternatives.length / 2) * (NODE_WIDTH + NODE_SPACING);
        nodes.push({
          state: altState,
          isTaken: false,
          isAlternative: true,
          isCurrent: false,
          isPossible: false,
          level,
          x: takenNodeX + offset,
          y: level * LEVEL_HEIGHT + 40,
          parentX: parentNode.x,
          parentY: parentNode.y,
        });
        altIndex++;
      });

      // Add the taken path (main branch)
      nodes.push({
        state: entry.to_state,
        isTaken: true,
        isAlternative: false,
        isCurrent: entry.to_state === currentState,
        isPossible: false,
        level,
        x: takenNodeX,
        y: level * LEVEL_HEIGHT + 40,
        parentX: parentNode.x,
        parentY: parentNode.y,
      });
    });

    // Add possible next states
    if (history.length > 0) {
      const possibleTransitions = STATE_CONFIG[currentState as keyof typeof STATE_CONFIG] || [];
      const currentLevel = history.length;
      const parentNode = nodes.find(n => n.isCurrent);
      
      let possibleIndex = 0;
      possibleTransitions.forEach((transition) => {
        if (nextStates.includes(transition.nextState)) {
          const offset = (possibleIndex - nextStates.length / 2 + 0.5) * (NODE_WIDTH + NODE_SPACING);
          nodes.push({
            state: transition.nextState,
            isTaken: false,
            isAlternative: false,
            isCurrent: false,
            isPossible: true,
            level: currentLevel + 1,
            x: takenNodeX + offset,
            y: (currentLevel + 1) * LEVEL_HEIGHT + 40,
            parentX: parentNode?.x || takenNodeX,
            parentY: parentNode?.y || currentLevel * LEVEL_HEIGHT + 40,
          });
          possibleIndex++;
        }
      });
    }

    return nodes;
  };

  const nodes = buildDecisionTree();
  
  // Calculate SVG dimensions
  const minX = Math.min(...nodes.map(n => n.x - NODE_WIDTH / 2));
  const maxX = Math.max(...nodes.map(n => n.x + NODE_WIDTH / 2));
  const maxY = Math.max(...nodes.map(n => n.y)) + NODE_HEIGHT + 40;
  const svgWidth = maxX - minX;
  const svgHeight = maxY;

  // Terminal states (no outgoing transitions)
  const TERMINAL_STATES = ['Refunded', 'Cancelled'];

  const getNodeColor = (node: TreeNode) => {
    // Terminal states when current should be green
    if (node.isCurrent && TERMINAL_STATES.includes(node.state)) {
      return { 
        fill: isDark ? '#064e3b' : '#d1fae5', 
        stroke: isDark ? '#10b981' : '#059669', 
        strokeWidth: 3 
      };
    }
    if (node.isCurrent) return { 
      fill: isDark ? '#1e3a8a' : '#dbeafe', 
      stroke: isDark ? '#3b82f6' : '#2563eb', 
      strokeWidth: 3 
    };
    if (node.isTaken) return { 
      fill: isDark ? '#064e3b' : '#d1fae5', 
      stroke: isDark ? '#10b981' : '#059669', 
      strokeWidth: 2.5 
    };
    if (node.isPossible) return { 
      fill: isDark ? '#1e3a8a' : '#dbeafe', 
      stroke: isDark ? '#60a5fa' : '#3b82f6', 
      strokeWidth: 2 
    };
    return { 
      fill: isDark ? '#374151' : '#f3f4f6', 
      stroke: isDark ? '#6b7280' : '#9ca3af', 
      strokeWidth: 1.5 
    };
  };

  const getLineColor = (node: TreeNode) => {
    if (node.isTaken) return isDark ? '#10b981' : '#059669';
    if (node.isPossible) return isDark ? '#60a5fa' : '#3b82f6';
    return isDark ? '#4b5563' : '#d1d5db';
  };

  const getLineStyle = (node: TreeNode) => {
    if (node.isPossible) return '4 4';
    return undefined;
  };

  return (
    <Card className="p-4 border h-full flex flex-col overflow-hidden">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-base font-semibold text-foreground">State Flow Tree</h2>
        <div className="flex items-center gap-3 text-xs">
          <div className="flex items-center gap-1.5">
            <div className="w-4 h-4 rounded border-2 border-green-600 bg-green-100 dark:bg-green-900/30" />
            <span className="text-muted-foreground">Path</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-4 h-4 rounded border-2 border-blue-500 bg-blue-100 dark:bg-blue-900/30" />
            <span className="text-muted-foreground">Current</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-4 h-4 rounded border-2 border-dashed border-blue-400 bg-blue-50 dark:bg-blue-900/20" />
            <span className="text-muted-foreground">Next</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-4 h-4 rounded border border-gray-400 bg-gray-100 dark:bg-gray-700" />
            <span className="text-muted-foreground">Skipped</span>
          </div>
        </div>
      </div>
      
      <div className="h-[400px] overflow-auto border-t pt-3">
        <svg
          width={svgWidth}
          height={svgHeight}
          className="mx-auto"
          style={{ minWidth: svgWidth, minHeight: svgHeight }}
        >
          {/* Draw connections first (so they appear behind nodes) */}
          {nodes.map((node, index) => {
            if (node.parentX !== undefined && node.parentY !== undefined) {
              const x1 = node.parentX - minX;
              const y1 = node.parentY + NODE_HEIGHT;
              const x2 = node.x - minX;
              const y2 = node.y;
              
              // Create curved path
              const midY = (y1 + y2) / 2;
              
              return (
                <path
                  key={`line-${index}`}
                  d={`M ${x1} ${y1} C ${x1} ${midY}, ${x2} ${midY}, ${x2} ${y2}`}
                  stroke={getLineColor(node)}
                  strokeWidth={node.isTaken ? 3 : 1.5}
                  strokeDasharray={getLineStyle(node)}
                  fill="none"
                  opacity={node.isAlternative ? 0.4 : 1}
                />
              );
            }
            return null;
          })}

          {/* Draw nodes */}
          {nodes.map((node, index) => {
            const colors = getNodeColor(node);
            const x = node.x - minX - NODE_WIDTH / 2;
            const y = node.y;
            
            return (
              <g key={`node-${index}`} opacity={node.isAlternative ? 0.6 : 1}>
                {/* Node rectangle */}
                <rect
                  x={x}
                  y={y}
                  width={NODE_WIDTH}
                  height={NODE_HEIGHT}
                  rx={6}
                  fill={colors.fill}
                  stroke={colors.stroke}
                  strokeWidth={colors.strokeWidth}
                />
                
                {/* State label */}
                <text
                  x={x + NODE_WIDTH / 2}
                  y={y + NODE_HEIGHT / 2 - 2}
                  textAnchor="middle"
                  className="text-xs font-semibold fill-foreground"
                >
                  {STATE_LABELS[node.state as keyof typeof STATE_LABELS] || node.state}
                </text>
                
                {/* Current indicator */}
                {node.isCurrent && (
                  <text
                    x={x + NODE_WIDTH / 2}
                    y={y + NODE_HEIGHT / 2 + 12}
                    textAnchor="middle"
                    className="text-[10px] font-bold"
                    fill={TERMINAL_STATES.includes(node.state) ? '#10b981' : '#3b82f6'}
                  >
                    {TERMINAL_STATES.includes(node.state) ? '✓ COMPLETED' : '● ACTIVE'}
                  </text>
                )}
                
                {/* Alternative indicator */}
                {node.isAlternative && (
                  <text
                    x={x + NODE_WIDTH / 2}
                    y={y + NODE_HEIGHT / 2 + 12}
                    textAnchor="middle"
                    className="text-[10px] fill-muted-foreground"
                  >
                    not taken
                  </text>
                )}
                
                {/* Possible indicator */}
                {node.isPossible && (
                  <text
                    x={x + NODE_WIDTH / 2}
                    y={y + NODE_HEIGHT / 2 + 12}
                    textAnchor="middle"
                    className="text-[10px] font-semibold fill-blue-500"
                  >
                    → available
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>
    </Card>
  );
};
