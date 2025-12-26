import { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { LayoutGrid, List } from 'lucide-react';
import { OrderList } from '../components/OrderList';
import { FilterBar } from '../components/FilterBar';
import { KanbanBoard } from '../components/KanbanBoard';
import type { OrderFilters } from '../types';

type ViewMode = 'list' | 'kanban';

const isValidView = (view: string | null): view is ViewMode => {
  return view === 'list' || view === 'kanban';
};

export const OrdersListPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const viewFromUrl = searchParams.get('view');
  const [baseFilters, setBaseFilters] = useState<OrderFilters>({ sort_by_date: 'desc' });
  const [page, setPage] = useState(1);

  // Validate and redirect if view parameter is invalid
  useEffect(() => {
    if (!isValidView(viewFromUrl)) {
      navigate('/orders?view=list', { replace: true });
    }
  }, [viewFromUrl, navigate]);

  // Don't render while redirecting to valid view
  if (!isValidView(viewFromUrl)) {
    return null;
  }

  const handleViewChange = (newView: ViewMode) => {
    setSearchParams({ view: newView });
  };

  const handleApplyFilters = (newFilters: OrderFilters) => {
    // Store filters without pagination parameters
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    const { limit: _limit, offset: _offset, ...filtersWithoutPagination } = newFilters;
    setBaseFilters(filtersWithoutPagination);
    setPage(1);
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

  // Create list filters with pagination
  const listFilters = {
    ...baseFilters,
    limit: 10,
    offset: (page - 1) * 10,
  };

  // Create kanban filters with limit but no pagination
  const kanbanFilters = {
    ...baseFilters,
    limit: 25,
  };

  return (
    <div className="container mx-auto px-4 py-6 space-y-6 max-w-7xl">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div className="space-y-2">
          <h1 className="text-3xl font-bold">Orders</h1>
          <p className="text-muted-foreground">
            Manage and view all your orders
          </p>
        </div>

        <div className="flex gap-2">
          <Button
            variant={viewFromUrl === 'list' ? 'default' : 'outline'}
            onClick={() => handleViewChange('list')}
            className="gap-2"
          >
            <List className="h-4 w-4" />
            List
          </Button>
          <Button
            variant={viewFromUrl === 'kanban' ? 'default' : 'outline'}
            onClick={() => handleViewChange('kanban')}
            className="gap-2"
          >
            <LayoutGrid className="h-4 w-4" />
            Kanban
          </Button>
        </div>
      </div>

      <FilterBar onApplyFilters={handleApplyFilters} />

      {viewFromUrl === 'list' ? (
        <OrderList 
          filters={listFilters} 
          page={page}
          onPageChange={handlePageChange}
        />
      ) : (
        <KanbanBoard filters={kanbanFilters} />
      )}
    </div>
  );
};
