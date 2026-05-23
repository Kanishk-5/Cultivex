import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, Leaf, Scan, Cloud, Droplets,
  TrendingUp, BarChart2, BookOpen, Bot,
  Settings, LogOut
} from 'lucide-react';
import { useAuthStore } from '../store/auth';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

export default function Sidebar() {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuthStore();
  const { language, sidebarCollapsed } = useSettingsStore();
  const t = useTranslation(language);

  const NAV_SECTIONS = [
    {
      label: t.mainFeatures,
      items: [
        { icon: LayoutDashboard, label: t.dashboard,           path: '/' },
        { icon: Leaf,            label: t.cropRecommend, path: '/crop' },
        { icon: Scan,            label: t.diseaseDetect,   path: '/disease' },
        { icon: Cloud,           label: t.weatherAnalysis,    path: '/weather' },
        { icon: Droplets,        label: t.soilMoisture,       path: '/soil' },
        { icon: TrendingUp,      label: t.marketPrices,       path: '/market' },
      ],
    },
    {
      label: t.tools,
      items: [
        { icon: BarChart2, label: t.analytics,   path: '/analytics' },
        { icon: BookOpen,  label: t.farmLedger, path: '/ledger' },
      ],
    },
    {
      label: t.aiAssistant,
      items: [
        { icon: Bot, label: t.chatVoice, path: '/chat' },
      ],
    },
  ];

  const initials = user?.name
    ? user.name.split(' ').map((n) => n[0]).join('').toUpperCase().slice(0, 2)
    : 'FA';

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside className={`sidebar${sidebarCollapsed ? ' collapsed' : ''}`}>
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="logo-icon">
          <Leaf size={16} />
        </div>
        <span className="logo-text">Cultivex</span>
      </div>

      {/* Navigation */}
      {NAV_SECTIONS.map((section) => (
        <div className="sidebar-section" key={section.label}>
          <div className="sidebar-section-label">{section.label}</div>
          {section.items.map(({ icon: Icon, label, path }) => {
            const isActive = path === '/'
              ? location.pathname === '/'
              : location.pathname.startsWith(path);
            return (
              <button
                key={path}
                className={`sidebar-nav-item${isActive ? ' active' : ''}`}
                onClick={() => navigate(path)}
              >
                <Icon size={15} />
                <span>{label}</span>
              </button>
            );
          })}
        </div>
      ))}

      {/* User Profile */}
      <div className="sidebar-bottom">
        <div className="sidebar-user cursor-pointer hover:bg-glass transition-colors" onClick={() => navigate('/profile')}>
          <div className="avatar">{initials}</div>
          <div className="user-info">
            <div className="user-name">{user?.name || t.farmer}</div>
            <div className="user-email">{user?.phone || ''}</div>
          </div>
        </div>
        <div className="sidebar-actions">
          <button className="icon-btn" title={t.settings}>
            <Settings size={15} />
          </button>
          <button className="icon-btn" title={t.logout} onClick={handleLogout}>
            <LogOut size={15} />
          </button>
        </div>
      </div>
    </aside>
  );
}
