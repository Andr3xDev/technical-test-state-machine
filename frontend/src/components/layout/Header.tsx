import type { FC } from 'react';
import { Link } from 'react-router-dom';
import logoImg from '../../assets/logo/logo.png';
import { ThemeToggle } from '../ThemeToggle';

interface HeaderProps {
  title?: string;
}

export const Header: FC<HeaderProps> = ({ title = 'Orders Management' }) => {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4 flex h-14 max-w-7xl items-center justify-between">
        <Link to="/" className="flex items-center gap-2.5 hover:opacity-80 transition-opacity">
          <img 
            src={logoImg} 
            alt="Logo" 
            className="h-8 w-8"
          />
          <h1 className="text-lg font-semibold">{title}</h1>
        </Link>
        
        <div className="flex items-center gap-4">
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
};
