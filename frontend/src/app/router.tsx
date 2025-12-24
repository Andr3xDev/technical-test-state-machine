import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from '../App';
import { OrdersListPage } from '@/features/orders/pages/OrdersListPage';
import { OrderDetailPage } from '@/features/orders/pages/OrderDetailPage';

/**
 * Application router configuration
 * Defines all routes and their components
 */
export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    children: [
      {
        index: true,
        element: <Navigate to="/orders?view=list" replace />,
      },
      {
        path: 'orders',
        element: <OrdersListPage />,
      },
      {
        path: 'orders/:orderId',
        element: <OrderDetailPage />,
      },
    ],
  },
  {
    path: '*',
    element: <Navigate to="/orders?view=list" replace />,
  },
]);

