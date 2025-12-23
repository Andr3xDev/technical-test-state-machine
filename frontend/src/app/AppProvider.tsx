import { type FC, type ReactNode } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { RouterProvider } from 'react-router-dom';
import { queryClient } from '../lib/queryClient';
import { router } from './router';

interface AppProviderProps {
  children?: ReactNode;
}

/**
 * Global application providers wrapper
 * Includes: QueryClient, Router, and other providers
 */
export const AppProvider: FC<AppProviderProps> = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
      {/* Future providers:
        - ThemeProvider (dark mode)
        - AuthProvider (authentication)
        - ToastProvider (notifications)
      */}
    </QueryClientProvider>
  );
};

