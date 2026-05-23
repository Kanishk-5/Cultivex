import React, { useEffect, useState } from 'react';
import { soilAPI } from '../api/client';
import { Droplets, RefreshCw, MapPin } from 'lucide-react';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const COLORS = { 'Very Dry':'var(--red)', Dry:'var(--amber)', Optimal:'var(--green)', Moist:'var(--blue)', Saturated:'var(--purple)' };

export default function SoilMoisture() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [data, setData]     = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]   = useState('');

  const fetchSoil = (lat, lon) => {
    setLoading(true); setError('');
    soilAPI.get(lat, lon, language)
      .then((r) => setData(r.data))
      .catch(() => setError(t.error))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (p) => fetchSoil(p.coords.latitude, p.coords.longitude),
        ()  => fetchSoil(20.59, 78.96)
      );
    } else fetchSoil(20.59, 78.96);
  }, []);

  const readings = data ? Object.entries(data.moisture_readings) : [];
  const labels = { 
    'surface_0_5cm': t.surface05, 
    'depth_10cm': t.depth10, 
    'depth_30cm': t.depth30, 
    'depth_60cm': t.depth60 
  };
  
  const statusLabels = {
    'Very Dry': t.veryDry,
    'Dry': t.dry,
    'Optimal': t.optimal,
    'Moist': t.moist,
    'Saturated': t.saturated
  };

  return (
    <div className="page-body">
      <div className="flex items-center justify-between" style={{ marginBottom:'1.5rem' }}>
        <div className="page-header" style={{marginBottom:0}}>
          <h1>💧 {t.soilMoisture}</h1>
          <p>{t.soilMoistureDesc}</p>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={() => fetchSoil(20.59, 78.96)} id="refresh-soil-btn">
          <RefreshCw size={13} /> {t.refresh}
        </button>
      </div>

      {loading && <div style={{textAlign:'center',padding:'3rem',color:'var(--muted)'}}>{t.loadingSensor}</div>}
      {error && <div className="alert alert-red">{error}</div>}

      {data && (
        <>
          {/* Overall Status Banner */}
          <div className="card mb-2" style={{ borderColor:`${COLORS[data.overall_status]}44`, background:`${COLORS[data.overall_status]}15`, marginBottom:'1.5rem' }}>
            <div className="flex items-center gap-2">
              <Droplets size={24} color={COLORS[data.overall_status]} />
              <div>
                <div style={{ fontWeight:700, fontSize:'1.1rem', color:COLORS[data.overall_status] }}>
                  {statusLabels[data.overall_status] || data.overall_status} {t.conditions}
                </div>
                <div className="text-sm" style={{color:'var(--text-secondary)', marginTop:'0.25rem'}}>{data.irrigation_advice}</div>
              </div>
            </div>
          </div>

          {/* Reading Cards */}
          <div style={{ display:'grid', gridTemplateColumns:'repeat(4,1fr)', gap:'1rem', marginBottom:'1.5rem' }}>
            {readings.map(([key, reading]) => {
              const color = COLORS[reading.status] || 'var(--muted)';
              return (
                <div className="card" key={key} style={{textAlign:'center', borderColor:`${color}33`}}>
                  <div className="text-xs text-muted" style={{marginBottom:'0.5rem'}}>{labels[key] || key}</div>
                  <div style={{fontSize:'2rem', fontWeight:800, color}}>{reading.value}%</div>
                  <div style={{marginTop:'0.5rem'}}>
                    <span className="badge" style={{background:`${color}20`, color, border:`1px solid ${color}44`}}>{statusLabels[reading.status] || reading.status}</span>
                  </div>
                  <div className="confidence-bar" style={{marginTop:'0.75rem'}}>
                    <div className="confidence-bar-fill" style={{width:`${reading.value}%`, background:color}} />
                  </div>
                </div>
              );
            })}
          </div>

          {/* Location + Next Check */}
          <div className="card">
            <div className="flex items-center gap-1 text-sm text-muted">
              <MapPin size={13} /> {data.location.lat.toFixed(2)}°N, {data.location.lon.toFixed(2)}°E
              <span style={{marginLeft:'auto'}}>{t.nextCheck} <strong style={{color:'var(--text)'}}>{data.next_check_hours}h</strong></span>
            </div>
            <div className="alert alert-blue mt-2" style={{marginTop:'0.75rem', fontSize:'0.8rem'}}>{data.note}</div>
          </div>
        </>
      )}
    </div>
  );
}
