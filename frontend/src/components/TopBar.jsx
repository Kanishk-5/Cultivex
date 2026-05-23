import React from 'react';
import { Link } from 'react-router-dom';
import { Menu, Search, Bell } from 'lucide-react';
import { useAuthStore } from '../store/auth';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

export default function TopBar() {
  const { user } = useAuthStore();
  const { language, setLanguage, toggleSidebar } = useSettingsStore();
  const t = useTranslation(language);

  const initials = user?.name
    ? user.name.split(' ').map((n) => n[0]).join('').toUpperCase().slice(0, 2)
    : 'FA';

  return (
    <header className="topbar">
      <button className="icon-btn" onClick={toggleSidebar} id="sidebar-toggle">
        <Menu size={18} />
      </button>

      {/* Search */}
      <div className="search-bar">
        <Search size={14} className="search-icon" />
        <input
          type="search"
          placeholder={t.searchPlaceholder}
          id="topbar-search"
        />
      </div>

      {/* Right controls */}
      <div className="topbar-right">
        {/* Language Selector */}
        <select 
          className="lang-select" 
          id="language-select"
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
        >
          <option value="en">🌐 English</option>
          <option value="ta">தமிழ் (Tamil)</option>
          <option value="hi">हिन्दी (Hindi)</option>
          <option value="te">తెలుగు (Telugu)</option>
        </select>

        {/* Notification Bell */}
        <button className="notif-btn" id="notifications-btn" title="Notifications">
          <Bell size={17} />
          <span className="notif-badge" />
        </button>

        {/* User Avatar + Status */}
        <Link to="/profile" className="flex items-center gap-1 no-underline text-inherit hover:opacity-80 transition-opacity">
          <div className="avatar">{initials}</div>
          <div style={{ display: 'flex', flexDirection: 'column', lineHeight: 1.2 }}>
            <span className="text-sm font-semibold">{user?.name || t.farmer}</span>
            <span className="status-badge" style={{ fontSize: '0.65rem' }}>{t.active}</span>
          </div>
        </Link>
      </div>
    </header>
  );
}
