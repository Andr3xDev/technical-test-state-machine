import { Outlet } from 'react-router-dom';
import { MainLayout } from './components/layout';

function App() {
  return (
    <MainLayout>
      <Outlet />
    </MainLayout>
  );
}

export default App;
