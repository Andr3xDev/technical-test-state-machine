import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from '../App';

// Future: Import order pages
// import { OrdersPage } from '@/features/orders/pages/OrdersPage';
// import { OrderDetailPage } from '@/features/orders/pages/OrderDetailPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      {
        index: true,
        element: <Navigate to="/orders" replace />,
      },
      {
        path: 'orders',
        element: (
          <div className="flex items-center justify-center min-h-[60vh]">
            <h2 className="text-2xl font-semibold text-muted-foreground">
              Orders Dashboard - Coming Soon
            </h2>
          </div>
        ),
      },
      // Future routes:
      // {
      //   path: 'orders/:id',
      //   element: <OrderDetailPage />,
      // },
    ],
  },
  {
    path: '*',
    element: (
      <div className="flex flex-col items-center justify-center min-h-screen gap-4">
        <h1 className="text-4xl font-bold">404</h1>
        <p className="text-muted-foreground">Page not found</p>
      </div>
    ),
  },
]);

