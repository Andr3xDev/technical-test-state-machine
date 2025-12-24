import { useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { LayoutGrid, List } from 'lucide-react';
import { OrderList } from '../components/OrderList';
import { FilterBar } from '../components/FilterBar';
import { KanbanBoard } from '../components/KanbanBoard';

type ViewMode = 'list' | 'kanban';

const isValidView = (view: string | null): view is ViewMode => {
  return view === 'list' || view === 'kanban';
};

export const OrdersListPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const viewFromUrl = searchParams.get('view');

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
            size="sm"
            onClick={() => handleViewChange('list')}
            className="gap-2"
          >
            <List className="h-4 w-4" />
            List
          </Button>
          <Button
            variant={viewFromUrl === 'kanban' ? 'default' : 'outline'}
            size="sm"
            onClick={() => handleViewChange('kanban')}
            className="gap-2"
          >
            <LayoutGrid className="h-4 w-4" />
            Kanban
          </Button>
        </div>
      </div>

      <FilterBar />

      {viewFromUrl === 'list' ? <OrderList /> : <KanbanBoard />}
    </div>
  );
};
