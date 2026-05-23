import React from 'react';
import { BrowserRouter, Routes, Route, Outlet } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import TopBar from './components/TopBar';
import ProtectedRoute from './components/ProtectedRoute';
import { useSettingsStore } from './store/settings';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import CropRecommend from './pages/CropRecommend';
import DiseaseDetect from './pages/DiseaseDetect';
import WeatherAnalysis from './pages/WeatherAnalysis';
import SoilMoisture from './pages/SoilMoisture';
import MarketPrices from './pages/MarketPrices';
import Analytics from './pages/Analytics';
import FarmLedger from './pages/FarmLedger';
import ChatVoice from './pages/ChatVoice';
import Profile from './pages/Profile';

function Layout() {
  const { sidebarCollapsed } = useSettingsStore();

  return (
    <div className={`layout${sidebarCollapsed ? ' collapsed' : ''}`}>
      <Sidebar />
      <div className="main-content">
        <TopBar />
        <div className="page-body">
          <Outlet />
        </div>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index          element={<Dashboard />} />
          <Route path="crop"     element={<CropRecommend />} />
          <Route path="disease"  element={<DiseaseDetect />} />
          <Route path="weather"  element={<WeatherAnalysis />} />
          <Route path="soil"     element={<SoilMoisture />} />
          <Route path="market"   element={<MarketPrices />} />
          <Route path="analytics"element={<Analytics />} />
          <Route path="ledger"   element={<FarmLedger />} />
          <Route path="chat"     element={<ChatVoice />} />
          <Route path="profile"  element={<Profile />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
