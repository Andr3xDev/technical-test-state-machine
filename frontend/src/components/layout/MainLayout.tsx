import { type FC, type ReactNode, useState } from 'react';
import { Header } from './Header';

type ViewMode = 'kanban' | 'list';

interface MainLayoutProps {
  children: ReactNode;
  defaultView?: ViewMode;
}

export const MainLayout: FC<MainLayoutProps> = ({ 
  children, 
  defaultView = 'kanban' 
}) => {
  // const [viewMode, setViewMode] = useState<ViewMode>(defaultView);

  return (
    <div className="min-h-screen flex flex-col bg-background">
      <Header />
      
      <main className="flex-1 container py-6">
        {/* View mode toggle - Future implementation */}
        <div className="mb-6 flex items-center justify-between">
          <div className="flex gap-2">
            {/* Placeholder for view mode buttons */}
            {/* 
            <Button 
              variant={viewMode === 'kanban' ? 'default' : 'outline'}
              onClick={() => setViewMode('kanban')}
            >
              Kanban
            </Button>
            <Button 
              variant={viewMode === 'list' ? 'default' : 'outline'}
              onClick={() => setViewMode('list')}
            >
              List
            </Button>
            */}
          </div>
          
          {/* Future: Filters, search, actions */}
          <div className="flex items-center gap-2">
            {/* Placeholder for future controls */}
          </div>
        </div>

        {/* Content area */}
        <div className="w-full">
          {children}
        </div>
      </main>

      {/* Future: Footer */}
    </div>
  );
};
