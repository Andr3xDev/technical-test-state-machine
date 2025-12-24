import { Input } from '@/components/ui/input';
import { Search } from 'lucide-react';

export const FilterBar = () => {
  // TODO: Implement state when connecting hooks
  
  return (
    <div className="relative max-w-sm">
      <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
      <Input
        placeholder="Search orders..."
        className="pl-9"
      />
    </div>
  );
};
