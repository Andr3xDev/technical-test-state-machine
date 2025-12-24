import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from '../App';
import { OrdersListPage } from '@/features/orders/pages/OrdersListPage';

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
    ],
  },
  {
    path: '*',
    element: <Navigate to="/orders?view=list" replace />,
  },
]);

