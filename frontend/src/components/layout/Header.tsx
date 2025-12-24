import type { FC } from 'react';
import { Link } from 'react-router-dom';
import logoImg from '../../assets/logo/logo.png';

interface HeaderProps {
  title?: string;
}

export const Header: FC<HeaderProps> = ({ title = 'Orders Management' }) => {
  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4 flex h-16 max-w-7xl items-center justify-between">
        <Link to="/" className="flex items-center gap-3 hover:opacity-80 transition-opacity">
          <img 
            src={logoImg} 
            alt="Logo" 
            className="h-10 w-10"
          />
          <h1 className="text-xl font-semibold">{title}</h1>
        </Link>
        
        {/* Espacio para futuras acciones: usuario, notificaciones, etc. */}
        <div className="flex items-center gap-4">
          {/* Placeholder para menú de usuario */}
        </div>
      </div>
    </header>
  );
};
