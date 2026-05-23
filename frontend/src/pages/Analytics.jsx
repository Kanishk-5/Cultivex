import React, { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';
import { analyticsAPI } from '../api/client';
import { Activity, Sprout, ShieldAlert, Bell } from 'lucide-react';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const PIE_COLORS = ['#3fb950','#58a6ff','#f85149','#e3b341','#bc8cff','#e879f9','#34d399','#fb923c'];

export default function Analytics() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [stats, setStats]     = useState({ total_predictions:0, crops_tracked:0, diseases_detected:0, alerts_this_week:2 });
  const [cropDist, setCropDist]   = useState([]);
  const [diseaseDist, setDiseaseDist] = useState([]);

  useEffect(() => {
    analyticsAPI.dashboardStats().then((r) => setStats(r.data)).catch(() => {});
    
    analyticsAPI.cropDistribution().then((r) => {
      const localized = r.data.map(item => ({
        ...item,
        crop: t.crops?.[item.crop] || item.crop
      }));
      setCropDist(localized);
    }).catch(() => {});

    analyticsAPI.diseaseDistribution().then((r) => {
      const localized = r.data.map(item => {
        const [p, d] = item.disease.split(': ');
        const name = d ? `${t.crops?.[p.toLowerCase()] || p}: ${d}` : item.disease;
        return { ...item, disease: name };
      });
      setDiseaseDist(localized);
    }).catch(() => {});
  }, [language]);

  const STAT_CARDS = [
    { icon: Activity,    label: t.totalPredictions,  value:stats.total_predictions,  color:'var(--green)',  bg:'var(--green-dim)' },
    { icon: Sprout,      label: t.cropsTracked,       value:stats.crops_tracked,      color:'var(--blue)',   bg:'var(--blue-dim)'  },
    { icon: ShieldAlert, label: t.diseasesDetected,   value:stats.diseases_detected,  color:'var(--red)',    bg:'var(--red-dim)'   },
    { icon: Bell,        label: t.alertsThisWeek,    value:stats.alerts_this_week,   color:'var(--amber)',  bg:'var(--amber-dim)' },
  ];

  return (
    <div className="page-body">
      <div className="page-header">
        <h1>📊 {t.analytics}</h1>
        <p>{t.analyticsDesc}</p>
      </div>

      {/* Stat Cards */}
      <div className="stat-cards" style={{marginBottom:'1.5rem'}}>
        {STAT_CARDS.map(({ icon:Icon, label, value, color, bg }) => (
          <div className="stat-card" key={label}>
            <div className="stat-icon" style={{background:bg, color}}><Icon size={18} /></div>
            <div><div className="stat-value">{value}</div><div className="stat-label">{label}</div></div>
          </div>
        ))}
      </div>

      <div style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:'1.25rem'}}>
        {/* Crop Distribution Bar Chart */}
        <div className="card">
          <h3 style={{marginBottom:'1rem'}}>{t.cropRecommend}</h3>
          {cropDist.length === 0 ? (
            <div style={{textAlign:'center', padding:'2rem', color:'var(--muted)'}}>{t.noData}</div>
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={cropDist}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="crop" tick={{fill:'var(--muted)', fontSize:11}} />
                <YAxis tick={{fill:'var(--muted)', fontSize:11}} />
                <Tooltip 
                  contentStyle={{background:'var(--card)', border:'1px solid var(--border)', borderRadius:6, color:'var(--text)'}}
                  formatter={(v) => [v, t.predictions]}
                />
                <Bar dataKey="count" fill="var(--green)" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Disease Pie Chart */}
        <div className="card">
          <h3 style={{marginBottom:'1rem'}}>{t.diseaseDetect}</h3>
          {diseaseDist.length === 0 ? (
            <div style={{textAlign:'center', padding:'2rem', color:'var(--muted)'}}>{t.noData}</div>
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={diseaseDist} dataKey="count" nameKey="disease" cx="50%" cy="50%" outerRadius={90} label={({name, percent})=>`${(percent*100).toFixed(0)}%`} labelLine={false}>
                  {diseaseDist.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip 
                  contentStyle={{background:'var(--card)', border:'1px solid var(--border)', borderRadius:6, color:'var(--text)'}}
                  formatter={(v) => [v, t.count]}
                />
                <Legend formatter={(v) => <span style={{fontSize:'0.75rem', color:'var(--text-secondary)'}}>{v}</span>} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Getting Started nudge when no data */}
      {cropDist.length === 0 && diseaseDist.length === 0 && (
        <div className="card" style={{marginTop:'1.25rem', textAlign:'center', padding:'2rem'}}>
          <Activity size={40} style={{opacity:0.2, margin:'0 auto 1rem'}} />
          <h3 style={{marginBottom:'0.5rem'}}>{t.welcome}</h3>
          <p className="text-muted">{t.analyticsDesc}</p>
        </div>
      )}
    </div>
  );
}
