import { useState, useCallback } from 'react';
import type { OrderState, SortOrder, OrderFilters } from '../types';

interface UseFilterBarResult {
  // Filter state
  orderId: string;
  selectedStatus: OrderState | 'all';
  dateFrom: string;
  dateTo: string;
  sortOrder: SortOrder;
  
  // Setters
  setOrderId: (value: string) => void;
  setSelectedStatus: (value: OrderState | 'all') => void;
  setDateFrom: (value: string) => void;
  setDateTo: (value: string) => void;
  setSortOrder: (value: SortOrder) => void;
  
  // Actions
  buildFilters: () => OrderFilters;
  clearFilters: () => void;
  hasActiveFilters: boolean;
}

/**
 * Custom hook for managing filter bar state and logic
 * Separates UI from business logic following SRP
 */
export const useFilterBar = (onApplyFilters: (filters: OrderFilters) => void): UseFilterBarResult => {
  const [orderId, setOrderId] = useState('');
  const [selectedStatus, setSelectedStatus] = useState<OrderState | 'all'>('all');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc');

  const buildFilters = useCallback((): OrderFilters => {
    const filters: OrderFilters = {
      sort_by_date: sortOrder,
      limit: 50,
    };

    if (orderId.trim()) {
      filters.order_id_contains = orderId.trim();
    }

    if (selectedStatus !== 'all') {
      filters.status = selectedStatus;
    }

    if (dateFrom) {
      filters.date_from = dateFrom;
    }

    if (dateTo) {
      filters.date_to = dateTo;
    }

    return filters;
  }, [orderId, selectedStatus, dateFrom, dateTo, sortOrder]);

  const clearFilters = useCallback(() => {
    setOrderId('');
    setSelectedStatus('all');
    setDateFrom('');
    setDateTo('');
    setSortOrder('desc');
    onApplyFilters({ sort_by_date: 'desc', limit: 50 });
  }, [onApplyFilters]);

  const hasActiveFilters =
    orderId.trim() !== '' ||
    selectedStatus !== 'all' ||
    dateFrom !== '' ||
    dateTo !== '' ||
    sortOrder !== 'desc';

  return {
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
  };
};
