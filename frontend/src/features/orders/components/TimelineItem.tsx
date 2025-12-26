import type { FC } from 'react';
import type { OrderHistoryEntry } from '../types';
import { TRIGGER_LABELS } from '../utils/stateConfig';

interface TimelineItemProps {
  entry: OrderHistoryEntry;
  isLast: boolean;
}

/**
 * Individual timeline item showing a single history event
 */
export const TimelineItem: FC<TimelineItemProps> = ({ entry, isLast }) => {
  const formattedDate = new Date(entry.timestamp).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
    hour12: true,
  });

  const triggerLabel = TRIGGER_LABELS[entry.trigger] || entry.trigger;
  
  // Format metadata for display (ignore available_states as it's used only for graph)
  const formatMetadata = (metadata?: Record<string, unknown>): string | null => {
    if (!metadata || Object.keys(metadata).length === 0) return null;
    const entries: string[] = [];
    if (metadata.reason) entries.push(`Reason: ${metadata.reason}`);
    if (metadata.amount) entries.push(`Amount: $${metadata.amount}`);
    if (metadata.error) entries.push(`Error: ${metadata.error}`);
    Object.entries(metadata).forEach(([key, value]) => {
      if (!['reason', 'amount', 'error', 'available_states'].includes(key)) {
        entries.push(`${key}: ${value}`);
      }
    });
    return entries.join('\n');
  };
  
  const metadataText = formatMetadata(entry.metadata);

  return (
    <div className="flex gap-3 group">
      {/* Timeline line & dot */}
      <div className="flex flex-col items-center">
        <div className="w-2.5 h-2.5 rounded-full bg-blue-500 mt-1.5 flex-shrink-0" />
        {!isLast && <div className="w-0.5 h-full bg-border mt-1" />}
      </div>

      {/* Content */}
      <div className={`flex-1 min-w-0 ${!isLast ? 'pb-6' : ''}`}>
        <div className="flex flex-col gap-1">
          {/* Trigger title */}
          <h4 className="font-semibold text-sm text-foreground break-words">{triggerLabel}</h4>

          {/* Date & Actor */}
          <div className="flex items-center gap-2 text-xs text-muted-foreground flex-wrap">
            <span>{formattedDate}</span>
            <span>•</span>
            <span className="break-words">{entry.actor}</span>
          </div>

          {/* State transition */}
          <div className="text-xs text-muted-foreground mt-0.5 break-words">
            {entry.from_state} → {entry.to_state}
          </div>

          {/* Metadata */}
          {metadataText && (
            <div className="text-xs text-muted-foreground mt-1 whitespace-pre-line break-words">{metadataText}</div>
          )}
        </div>
      </div>
    </div>
  );
};
