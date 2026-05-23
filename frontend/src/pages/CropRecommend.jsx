import React, { useState } from 'react';
import {
  Leaf, Thermometer, Droplets, CloudRain, FlaskConical,
  Wind, Zap, CheckCircle, ChevronDown, ChevronUp, MapPin, History, Sparkles
} from 'lucide-react';
import { cropAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const CROP_EMOJI = {
  rice:'🌾', maize:'🌽', chickpea:'🫘', kidneybeans:'🫘', pigeonpeas:'🫘',
  mothbeans:'🫘', mungbean:'🫘', blackgram:'🫘', lentil:'🫘', pomegranate:'🍎',
  banana:'🍌', mango:'🥭', grapes:'🍇', watermelon:'🍉', muskmelon:'🍈',
  apple:'🍎', orange:'🍊', papaya:'🍈', coconut:'🥥', cotton:'🌿',
  jute:'🌿', coffee:'☕',
};

function AccordionItem({ title, children, defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="accordion-item">
      <div className="accordion-header" onClick={() => setOpen(!open)}>
        {title} {open ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
      </div>
      {open && <div className="accordion-body">{children}</div>}
    </div>
  );
}

export default function CropRecommend() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [form, setForm]     = useState({ N:'', P:'', K:'', temperature:'', humidity:'', ph:'', rainfall:'' });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [result, setResult]   = useState(null);
  const [apiError, setApiError] = useState('');
  const [locLoading, setLocLoading] = useState(false);

  const FIELDS = [
    { key: 'N',           label: t.nitrogen,    unit: 'kg/ha',  min: 0,   max: 140, step: 1,    hint: `${t.match}: 0–140`,    icon: FlaskConical },
    { key: 'P',           label: t.phosphorus,  unit: 'kg/ha',  min: 5,   max: 145, step: 1,    hint: `${t.match}: 5–145`,    icon: FlaskConical },
    { key: 'K',           label: t.potassium,   unit: 'kg/ha',  min: 5,   max: 205, step: 1,    hint: `${t.match}: 5–205`,    icon: FlaskConical },
    { key: 'temperature', label: t.temperature,     unit: '°C',     min: 8,   max: 44,  step: 0.1,  hint: `${t.match}: 8–44°C`,   icon: Thermometer },
    { key: 'humidity',    label: t.humidity,        unit: '%',      min: 14,  max: 100, step: 0.1,  hint: `${t.match}: 14–100%`,  icon: Droplets },
    { key: 'ph',          label: t.phLevel,        unit: 'pH',     min: 3.5, max: 10,  step: 0.1,  hint: `${t.match}: 3.5–10`,   icon: FlaskConical },
    { key: 'rainfall',    label: t.rain,            unit: 'mm',     min: 20,  max: 300, step: 0.1,  hint: `${t.match}: 20–300 mm`,icon: CloudRain },
  ];

  const update = (k) => (e) => {
    setForm((f) => ({ ...f, [k]: e.target.value }));
    setErrors((er) => ({ ...er, [k]: '' }));
  };

  const validate = () => {
    const errs = {};
    FIELDS.forEach(({ key, min, max, label }) => {
      const v = parseFloat(form[key]);
      if (form[key] === '' || isNaN(v)) errs[key] = `${label} ${t.required}`;
      else if (v < min || v > max) errs[key] = `${t.mustBeBetween} ${min} ${t.and} ${max}`;
    });
    return errs;
  };

  const autoFillWeather = () => {
    setLocLoading(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { default: axios } = await import('axios');
          const key = import.meta.env.VITE_OW_KEY || '';
          if (key) {
            const r = await axios.get(`https://api.openweathermap.org/data/2.5/weather?lat=${pos.coords.latitude}&lon=${pos.coords.longitude}&appid=${key}&units=metric`);
            setForm((f) => ({ ...f, temperature: r.data.main.temp.toFixed(1), humidity: r.data.main.humidity.toFixed(0) }));
          } else {
            setForm((f) => ({ ...f, temperature: '28', humidity: '65' }));
          }
        } catch { setForm((f) => ({ ...f, temperature: '28', humidity: '65' })); }
        setLocLoading(false);
      },
      () => { setLocLoading(false); }
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError('');
    const errs = validate();
    if (Object.keys(errs).length) { setErrors(errs); return; }
    setLoading(true);
    try {
      const payload = { lang: language };
      FIELDS.forEach(({ key }) => { payload[key] = parseFloat(form[key]); });
      const resp = await cropAPI.recommend(payload);
      setResult(resp.data);
    } catch (err) {
      setApiError(err.response?.data?.detail || 'Failed to get recommendation. Is the backend running?');
    } finally { setLoading(false); }
  };

  const confInfo = (level) => {
    switch (level) {
      case 'high': return { color: '#3fb950', text: t.highConfidence, bg: 'rgba(63, 185, 80, 0.15)' };
      case 'medium': return { color: '#d29922', text: t.moderate, bg: 'rgba(210, 153, 34, 0.15)' };
      case 'low': return { color: '#f0883e', text: t.lowConfidence, bg: 'rgba(240, 136, 62, 0.15)' };
      case 'very_low': return { color: '#f85149', text: t.uncertain, bg: 'rgba(248, 81, 73, 0.15)' };
      default: return { color: 'var(--muted)', text: level, bg: 'var(--border)' };
    }
  };

  const SegmentedBar = ({ percent, color }) => (
    <div style={{ display: 'flex', gap: '2px', height: '8px', width: '100%', marginTop: '0.5rem' }}>
      {[...Array(10)].map((_, i) => (
        <div 
          key={i} 
          style={{ 
            flex: 1, 
            background: (i + 1) * 10 <= percent ? color : 'rgba(255,255,255,0.05)',
            borderRadius: '2px',
            transition: 'background 0.3s ease'
          }} 
        />
      ))}
    </div>
  );

  const scrollToForm = () => {
    const formElement = document.querySelector('form');
    if (formElement) {
      formElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
      const rain = document.getElementById('field-rainfall');
      const hum = document.getElementById('field-humidity');
      if (rain) { rain.style.boxShadow = '0 0 0 3px rgba(63, 185, 80, 0.3)'; setTimeout(() => rain.style.boxShadow = '', 3000); }
      if (hum) { hum.style.boxShadow = '0 0 0 3px rgba(63, 185, 80, 0.3)'; setTimeout(() => hum.style.boxShadow = '', 3000); }
    }
  };

  return (
    <div className="page-body">
      <div className="page-header">
        <h1>🌾 {t.cropRecommend}</h1>
        <p>{t.cropRecommendDesc}</p>
      </div>

      <div className="two-panel">
        <div>
          <div className="card">
            <div className="flex items-center justify-between mb-2">
              <h3 style={{ marginBottom: 0 }}>{t.soilWeatherParams}</h3>
              <button className="btn btn-secondary btn-sm" onClick={autoFillWeather} disabled={locLoading} id="autofill-weather-btn">
                <MapPin size={13} /> {locLoading ? t.detecting : t.autofillWeather}
              </button>
            </div>

            {apiError && <div className="alert alert-red mb-2" style={{ marginBottom: '1rem' }}>{apiError}</div>}

            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', marginTop: '1rem' }}>
              {FIELDS.map(({ key, label, unit, min, max, step, hint, icon: Icon }) => (
                <div className="form-group" key={key}>
                  <label className="form-label" htmlFor={`field-${key}`}>
                    <span className="flex items-center gap-1"><Icon size={12} /> {label}</span>
                  </label>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <input
                      id={`field-${key}`}
                      type="number"
                      min={min} max={max} step={step}
                      value={form[key]}
                      onChange={update(key)}
                      placeholder={`${min}–${max}`}
                      style={{ borderColor: errors[key] ? 'var(--red)' : undefined }}
                    />
                    <span style={{ minWidth: '3.5rem', color: 'var(--muted)', fontSize: '0.78rem' }}>{unit}</span>
                  </div>
                  {errors[key] ? <span className="form-error">{errors[key]}</span> : <span className="form-hint">{hint}</span>}
                </div>
              ))}

              <button id="get-recommendation-btn" type="submit" className="btn btn-primary btn-full btn-lg" disabled={loading} style={{ marginTop: '0.5rem' }}>
                {loading ? <><span className="spinner" /> {t.analyzing}</> : <><Zap size={15} /> {t.getRecommendation}</>}
              </button>
            </form>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {!result ? (
            <div className="card" style={{ textAlign: 'center', padding: '3rem 2rem', color: 'var(--muted)' }}>
              <Leaf size={48} style={{ opacity: 0.2, margin: '0 auto 1rem' }} />
              <p>{t.chatGreeting}<br /><strong style={{ color: 'var(--text)' }}>{t.getRecommendation}</strong></p>
            </div>
          ) : (
            <>
              {result.input_quality === 'unusual' && (
                <div className="alert alert-amber" style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                  <Zap size={18} />
                  <p style={{ fontSize: '0.85rem', margin: 0 }}>
                    <strong>{t.unusualInput}:</strong> {t.unusualInputDesc}
                  </p>
                </div>
              )}

              <div className="card" style={{ borderColor: confInfo(result.confidence_level).color + '44', background: 'linear-gradient(135deg, ' + confInfo(result.confidence_level).color + '11 0%, var(--card) 100%)' }}>
                <div className="flex items-center justify-between" style={{ marginBottom: '1rem' }}>
                  <div className="flex items-center gap-1">
                    <CheckCircle size={16} color="var(--green)" />
                    <span className="text-xs text-muted font-semibold" style={{ textTransform: 'uppercase', letterSpacing: '0.06em' }}>{t.topRecommendation}</span>
                  </div>
                  <div style={{ 
                    background: confInfo(result.confidence_level).bg, 
                    color: confInfo(result.confidence_level).color,
                    padding: '0.2rem 0.6rem',
                    borderRadius: '2rem',
                    fontSize: '0.7rem',
                    fontWeight: 700,
                    border: `1px solid ${confInfo(result.confidence_level).color}33`
                  }}>
                    {confInfo(result.confidence_level).text}
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span style={{ fontSize: '3.5rem', filter: 'drop-shadow(0 0 10px rgba(0,0,0,0.3))' }}>{CROP_EMOJI[result.recommended_crop] || '🌿'}</span>
                  <div>
                    <div style={{ fontSize: '2rem', fontWeight: 800, textTransform: 'capitalize', lineHeight: 1 }}>
                      {t.crops?.[result.recommended_crop] || result.recommended_crop}
                    </div>
                    <div style={{ color: 'var(--text)', fontWeight: 600, fontSize: '1.1rem', marginTop: '0.25rem' }}>
                      {result.confidence.toFixed(1)}% <span className="text-muted" style={{ fontSize: '0.8rem', fontWeight: 400 }}>{t.match}</span>
                    </div>
                  </div>
                </div>

                <div style={{ marginTop: '1.25rem' }}>
                  <SegmentedBar percent={result.confidence} color={confInfo(result.confidence_level).color} />
                </div>
              </div>

              <div className="card" style={{ borderLeft: `4px solid var(--green)` }}>
                <h4 className="flex items-center gap-1" style={{ fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                  <Sparkles size={14} className="text-green" /> {t.whyThisCrop}
                </h4>
                <ul style={{ margin: 0, paddingLeft: '1.2rem', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                  <li style={{ marginBottom: '0.25rem' }}>{result.top_3[0].why_selected}</li>
                </ul>
              </div>

              <div className="card">
                <div className="section-title" style={{ marginBottom: '1rem' }}>{t.possibleAlternatives}</div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {result.top_3.map((item) => (
                    <div 
                      key={item.rank} 
                      className="card" 
                      style={{ 
                        padding: '0.75rem', 
                        background: 'rgba(255,255,255,0.02)', 
                        border: item.rank === 1 ? '1px solid var(--green-dim)' : '1px solid var(--border)',
                        boxShadow: item.rank === 1 ? '0 0 15px rgba(63, 185, 80, 0.1)' : 'none'
                      }}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <div className="flex items-center gap-1">
                          <span style={{ fontSize: '1.2rem' }}>{CROP_EMOJI[item.crop] || '🌿'}</span>
                          <span style={{ textTransform: 'capitalize', fontWeight: 600, fontSize: '0.9rem' }}>
                            {t.crops?.[item.crop] || item.crop}
                          </span>
                          {item.rank === 1 && <span className="badge badge-green" style={{ fontSize: '0.6rem', padding: '0 0.3rem' }}>{t.bestMatch}</span>}
                        </div>
                        <span style={{ fontSize: '0.85rem', fontWeight: 700 }}>{item.confidence.toFixed(1)}%</span>
                      </div>
                      <div style={{ height: '4px', background: 'rgba(255,255,255,0.05)', borderRadius: '2px', overflow: 'hidden', marginBottom: '0.5rem' }}>
                        <div style={{ height: '100%', width: `${item.confidence}%`, background: confInfo(item.confidence_level).color }} />
                      </div>
                      <div className="text-xs text-muted" style={{ fontStyle: 'italic' }}>
                        {item.why_selected}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card p-0">
                <div className="accordion">
                  <AccordionItem title={`🌱 ${t.cultivationTips}`} defaultOpen>
                    <div style={{ fontSize: '0.9rem', lineHeight: 1.6 }}>{result.cultivation_tips}</div>
                  </AccordionItem>
                  <AccordionItem title={`💧 ${t.wateringSchedule}`}>
                    <div style={{ fontSize: '0.9rem', lineHeight: 1.6 }}>{result.watering_schedule}</div>
                  </AccordionItem>
                  <AccordionItem title={`📅 ${t.seasonYield}`}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', fontSize: '0.9rem' }}>
                      <div><strong>{t.bestSeason}:</strong> {result.best_season}</div>
                      <div><strong>{t.estimatedYield}:</strong> {result.estimated_yield}</div>
                    </div>
                  </AccordionItem>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
