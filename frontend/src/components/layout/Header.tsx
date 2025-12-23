import type { FC } from 'react';
import logoImg from '../../assets/logo/logo.png';

interface HeaderProps {
  title?: string;
}

export const Header: FC<HeaderProps> = ({ title = 'Orders Management' }) => {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-14 items-center">
        <div className="flex items-center gap-2">
          <img 
            src={logoImg} 
            alt="Logo" 
            className="h-8 w-8"
          />
          <h1 className="text-xl font-semibold">{title}</h1>
        </div>
        
        {/* Future: Navigation, user menu, notifications */}
        <div className="ml-auto flex items-center gap-4">
          {/* Placeholder for future actions */}
        </div>
      </div>
    </header>
  );
};
