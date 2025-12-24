import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Search, Filter, Calendar } from 'lucide-react';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import type { OrderState, SortOrder, OrderFilters } from '../types';
import { useFilterBar } from '../hooks/useFilterBar';

const ORDER_STATUSES: Array<{ label: string; value: OrderState }> = [
  { label: 'Pending', value: 'Pending' },
  { label: 'On Hold', value: 'OnHold' },
  { label: 'Pending Payment', value: 'PendingPayment' },
  { label: 'Confirmed', value: 'Confirmed' },
  { label: 'Processing', value: 'Processing' },
  { label: 'Shipped', value: 'Shipped' },
  { label: 'Delivered', value: 'Delivered' },
  { label: 'Returning', value: 'Returning' },
  { label: 'Returned', value: 'Returned' },
  { label: 'Refunded', value: 'Refunded' },
  { label: 'Cancelled', value: 'Cancelled' },
];

interface FilterBarProps {
  onApplyFilters: (filters: OrderFilters) => void;
}

/**
 * Filter bar component for searching and filtering orders
 * Uses custom hook for state management following SRP
 */
export const FilterBar = ({ onApplyFilters }: FilterBarProps) => {
  const {
    orderId,
    selectedStatus,
    dateFrom,
    dateTo,
    sortOrder,
    setOrderId,
    setSelectedStatus,
    setDateFrom,
    setDateTo,
    setSortOrder,
    buildFilters,
    clearFilters,
    hasActiveFilters,
  } = useFilterBar(onApplyFilters);

  const handleApplyFilters = () => {
    onApplyFilters(buildFilters());
  };

  return (
    <div className="border rounded-lg p-3 space-y-3.5 bg-card">
      <div className="flex items-center gap-2 text-sm font-medium">
        <Filter className="h-3.5 w-3.5" />
        <span>Filters</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-[2fr_1fr_1fr_1fr_1fr] gap-3 items-end pt-0.5">
        {/* Order ID Search */}
        <div className="flex flex-col gap-1.5 w-full">
          <label className="text-xs font-medium">Order ID</label>
          <div className="relative w-full">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
            <Input
              placeholder="Search by ID..."
              className="pl-9 w-full"
              value={orderId}
              onChange={(e) => setOrderId(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  handleApplyFilters();
                }
              }}
            />
          </div>
        </div>

        {/* Status Select */}
        <div className="flex flex-col gap-1.5 w-full">
          <label className="text-xs font-medium">Status</label>
          <Select value={selectedStatus} onValueChange={(value) => setSelectedStatus(value as OrderState | 'all')}>
            <SelectTrigger className="w-full">
              <SelectValue placeholder="All statuses" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Statuses</SelectItem>
              {ORDER_STATUSES.map((status) => (
                <SelectItem key={status.value} value={status.value}>
                  {status.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        {/* Date From */}
        <div className="flex flex-col gap-1.5 w-full">
          <label className="text-xs font-medium">From Date</label>
          <div className="relative w-full">
            <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground pointer-events-none" />
            <Input
              type="date"
              className="pl-9 w-full"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
            />
          </div>
        </div>

        {/* Date To */}
        <div className="flex flex-col gap-1.5 w-full">
          <label className="text-xs font-medium">To Date</label>
          <div className="relative w-full">
            <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground pointer-events-none" />
            <Input
              type="date"
              className="pl-9 w-full"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
            />
          </div>
        </div>

        {/* Sort Order */}
        <div className="flex flex-col gap-1.5 w-full">
          <label className="text-xs font-medium">Sort by Date</label>
          <Select value={sortOrder} onValueChange={(value) => setSortOrder(value as SortOrder)}>
            <SelectTrigger className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="desc">Newest First</SelectItem>
              <SelectItem value="asc">Oldest First</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-2 justify-end mt-3.5 pt-0.5">
        {hasActiveFilters && (
          <Button variant="outline" onClick={clearFilters}>
            Clear Filters
          </Button>
        )}
        <Button onClick={handleApplyFilters}>
          Apply Filters
        </Button>
      </div>
    </div>
  );
};

