import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Leaf, Scan, Cloud, TrendingUp, BarChart2, Bot, ArrowRight, Activity, Sprout, ShieldAlert, Bell } from 'lucide-react';
import { analyticsAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

export default function Dashboard() {
  const navigate = useNavigate();
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [stats, setStats] = useState({ total_predictions: 0, crops_tracked: 0, diseases_detected: 0, alerts_this_week: 2 });

  const FEATURE_CARDS = [
    {
      icon: Leaf, color: 'var(--green)', bg: 'var(--green-dim)',
      title: t.cropRecommend,
      desc: t.cropRecommendDesc,
      path: '/crop', badge: t.mostUsed,
    },
    {
      icon: Scan, color: 'var(--red)', bg: 'var(--red-dim)',
      title: t.diseaseDetect,
      desc: t.diseaseDetectDesc,
      path: '/disease', badge: t.aiPowered,
    },
    {
      icon: Cloud, color: 'var(--blue)', bg: 'var(--blue-dim)',
      title: t.weatherAnalysis,
      desc: t.weatherAnalysisDesc,
      path: '/weather', badge: t.live,
    },
    {
      icon: TrendingUp, color: 'var(--amber)', bg: 'var(--amber-dim)',
      title: t.marketPrices,
      desc: t.marketPricesDesc,
      path: '/market', badge: t.dailyUpdated,
    },
    {
      icon: BarChart2, color: 'var(--purple)', bg: 'var(--purple-dim)',
      title: t.analytics,
      desc: t.analyticsDesc,
      path: '/analytics', badge: null,
    },
    {
      icon: Bot, color: '#e879f9', bg: 'rgba(232,121,249,0.1)',
      title: t.chatVoice,
      desc: t.chatVoiceDesc,
      path: '/chat', badge: t.comingSoon,
    },
  ];

  useEffect(() => {
    analyticsAPI.dashboardStats()
      .then((r) => setStats(r.data))
      .catch(() => {});
  }, []);

  const STAT_CARDS = [
    { icon: Activity, label: t.totalPredictions, value: stats.total_predictions, color: 'var(--green)', bg: 'var(--green-dim)' },
    { icon: Sprout,   label: t.cropsTracked,     value: stats.crops_tracked,     color: 'var(--blue)',  bg: 'var(--blue-dim)'  },
    { icon: ShieldAlert, label: t.diseasesDetected, value: stats.diseases_detected, color: 'var(--red)',  bg: 'var(--red-dim)'   },
    { icon: Bell,     label: t.alertsThisWeek,   value: stats.alerts_this_week,  color: 'var(--amber)', bg: 'var(--amber-dim)' },
  ];

  return (
    <div className="page-body">
      <div className="page-header">
        <h1>{t.welcome}</h1>
        <p>{t.tagline}</p>
      </div>

      {/* Stat Cards */}
      <div className="stat-cards">
        {STAT_CARDS.map(({ icon: Icon, label, value, color, bg }) => (
          <div className="stat-card" key={label}>
            <div className="stat-icon" style={{ background: bg, color }}>
              <Icon size={18} />
            </div>
            <div>
              <div className="stat-value">{value}</div>
              <div className="stat-label">{label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Section Label */}
      <div className="section-title">{t.quickAccess}</div>

      {/* Feature Cards */}
      <div className="feature-grid">
        {FEATURE_CARDS.map(({ icon: Icon, color, bg, title, desc, path, badge }) => (
          <div
            key={path}
            className="feature-card"
            onClick={() => navigate(path)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => e.key === 'Enter' && navigate(path)}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div className="feature-icon" style={{ background: bg, color }}>
                <Icon size={20} />
              </div>
              {badge && (
                <span className="badge" style={{ background: bg, color, border: `1px solid ${color}33`, fontSize: '0.68rem' }}>
                  {badge}
                </span>
              )}
            </div>
            <h3>{title}</h3>
            <p>{desc}</p>
            <div className="arrow">
              <ArrowRight size={15} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
