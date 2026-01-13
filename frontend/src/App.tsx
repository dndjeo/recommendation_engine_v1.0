import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/common/Layout';
import Dashboard from './pages/Dashboard';
import ServiceManage from './pages/ServiceManage';
import ItemManage from './pages/ItemManage';
import UserManage from './pages/UserManage';
import InteractionManage from './pages/InteractionManage';
import TrainingManage from './pages/TrainingManage';
import ModelManage from './pages/ModelManage';
import RecommendationView from './pages/RecommendationView';

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/services" element={<ServiceManage />} />
          <Route path="/items" element={<ItemManage />} />
          <Route path="/users" element={<UserManage />} />
          <Route path="/interactions" element={<InteractionManage />} />
          <Route path="/training" element={<TrainingManage />} />
          <Route path="/models" element={<ModelManage />} />
          <Route path="/recommendations" element={<RecommendationView />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
