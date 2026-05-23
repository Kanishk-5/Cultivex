import React, { useEffect, useState } from 'react';
import { Cloud, Wind, Droplets, Thermometer, MapPin, RefreshCw, Search } from 'lucide-react';
import { weatherAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

export default function WeatherAnalysis() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState('');
  const [search, setSearch]   = useState('');
  const [results, setResults] = useState([]);
  const [coords, setCoords]   = useState({ lat: 20.5937, lon: 78.9629 }); // default to India center
  const [mapOverlay, setMapOverlay] = useState('wind'); // default map overlay

  const fetchWeather = async (lat, lon) => {
    setLoading(true); setError('');
    setCoords({ lat, lon });
    try {
      const r = await weatherAPI.get(lat, lon, language);
      setWeather(r.data);
      setResults([]); // Clear search results after selection
      setSearch(''); // Clear search input
    } catch (err) {
      setError(t.error + ': Failed to load weather.');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    const q = e.target.value;
    setSearch(q);
    if (q.length > 2) {
      weatherAPI.search(q)
        .then((r) => setResults(r.data))
        .catch(() => {});
    } else {
      setResults([]);
    }
  };

  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => fetchWeather(pos.coords.latitude, pos.coords.longitude),
        () => fetchWeather(20.5937, 78.9629)
      );
    } else {
      fetchWeather(20.5937, 78.9629);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (loading) return (
    <div className="page-body" style={{ display:'flex', alignItems:'center', justifyContent:'center', minHeight:'60vh' }}>
      <div style={{ textAlign:'center' }}><span className="spinner" style={{ width:32, height:32, borderWidth:3 }} /><p style={{ marginTop:'1rem', color:'var(--muted)' }}>{t.detecting}</p></div>
    </div>
  );

  return (
    <div className="page-body">
      <div className="flex items-center justify-between" style={{ marginBottom:'1.5rem' }}>
        <div className="page-header" style={{ marginBottom:0 }}>
          <h1>🌤️ {t.weatherAnalysis}</h1>
          <p>{t.weatherAnalysisDesc}</p>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={() => fetchWeather(coords.lat, coords.lon)} id="refresh-weather-btn">
          <RefreshCw size={13} /> {t.refresh}
        </button>
      </div>

      {error && <div className="alert alert-red mb-2">{error}</div>}

      {/* Location Search */}
      <div className="card mb-1-5" style={{ padding: '0.75rem', position: 'relative' }}>
        <div className="flex items-center gap-1">
          <Search size={16} className="text-muted" />
          <input
            type="text"
            className="input"
            placeholder={t.searchCity}
            style={{ border: 'none', padding: '0.25rem', flex: 1 }}
            value={search}
            onChange={handleSearch}
          />
          {results.length > 0 && (
            <div className="card shadow-lg" style={{ 
              position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 100, 
              marginTop: '0.5rem', background: 'var(--bg-secondary)', border: '1px solid var(--border)' 
            }}>
              {results.map((r, i) => (
                <div 
                  key={i} 
                  className="p-1 cursor-pointer hover-bg" 
                  style={{ padding: '0.75rem', borderBottom: i < results.length - 1 ? '1px solid var(--border)' : 'none' }}
                  onClick={() => fetchWeather(r.lat, r.lon)}
                >
                  <div className="font-bold">{r.name}</div>
                  <div className="text-xs text-muted">{r.state ? `${r.state}, ` : ''}{r.country}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {weather && (
        <>
          {/* Current conditions */}
          <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr 1fr', gap:'1rem', marginBottom:'1.5rem' }}>
            {[
              { icon: Thermometer, label: t.temperature, value:`${weather.current.temperature}°C`, sub:`${t.feelsLike} ${weather.current.feels_like}°C`, color:'var(--red)', bg:'var(--red-dim)' },
              { icon: Droplets,    label: t.humidity,    value:`${weather.current.humidity}%`,     sub: t.relativeHumidity,            color:'var(--blue)', bg:'var(--blue-dim)' },
              { icon: Wind,        label: t.windSpeed,  value:`${weather.current.wind_speed} m/s`, sub: t.surfaceWind,                color:'var(--purple)', bg:'var(--purple-dim)' },
              { icon: Cloud,       label: t.condition,   value:weather.current.icon,               sub:weather.current.description,   color:'var(--amber)', bg:'var(--amber-dim)' },
            ].map(({ icon: Icon, label, value, sub, color, bg }) => (
              <div className="card" key={label} style={{ textAlign:'center' }}>
                <div className="stat-icon" style={{ background:bg, color, margin:'0 auto 0.75rem' }}><Icon size={18} /></div>
                <div style={{ fontSize: label === t.condition ? '2rem' : '1.5rem', fontWeight:700, lineHeight: 1 }}>{value}</div>
                <div className="text-xs text-muted" style={{ marginTop:'0.35rem' }}>{label}</div>
                <div className="text-xs" style={{ color, marginTop:'0.2rem' }}>{sub}</div>
              </div>
            ))}
          </div>

          {/* Location */}
          <div className="flex items-center gap-1 text-muted text-sm mb-2" style={{ marginBottom:'1rem' }}>
            <MapPin size={13} /> {weather.location}
            {weather.note && <span className="badge badge-amber" style={{ marginLeft:'0.5rem' }}>{weather.note}</span>}
          </div>

          {/* Farming Advice */}
          <div className="card" style={{ borderColor:'rgba(63,185,80,0.3)', background:'var(--green-dim)', marginBottom:'1.5rem' }}>
            <div className="flex items-center gap-1 mb-1">
              <span style={{ fontSize:'1.1rem' }}>🌾</span>
              <h4>{t.weatherAdvice}</h4>
            </div>
            <p style={{ color:'var(--text-secondary)', lineHeight:1.7 }}>{weather.farming_advice}</p>
          </div>

          {/* Live Weather Map */}
          <div className="flex items-center justify-between mb-1" style={{ marginBottom: '1rem' }}>
            <div className="section-title" style={{ marginBottom: 0 }}>{t.interactiveMap}</div>
            <div className="flex gap-1">
              <button 
                className={`btn btn-sm ${mapOverlay === 'wind' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setMapOverlay('wind')}
              >{t.wind}</button>
              <button 
                className={`btn btn-sm ${mapOverlay === 'rh' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setMapOverlay('rh')}
              >{t.humidity}</button>
              <button 
                className={`btn btn-sm ${mapOverlay === 'temp' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setMapOverlay('temp')}
              >{t.temperature}</button>
              <button 
                className={`btn btn-sm ${mapOverlay === 'rain' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setMapOverlay('rain')}
              >{t.rain}</button>
            </div>
          </div>
          <div className="card" style={{ padding: 0, overflow: 'hidden', height: '400px', marginBottom: '1.5rem' }}>
            <iframe
              width="100%"
              height="100%"
              src={`https://embed.windy.com/embed2.html?lat=${coords.lat}&lon=${coords.lon}&detailLat=${coords.lat}&detailLon=${coords.lon}&width=650&height=400&zoom=6&level=surface&overlay=${mapOverlay}&product=ecmwf&menu=&message=&marker=true&calendar=now&city=&type=map&location=coordinates&detail=&metricWind=km%2Fh&metricTemp=%C2%B0C&radarRange=-1`}
              frameBorder="0"
              title={t.interactiveMap}
            ></iframe>
          </div>

          {/* 7-Day Forecast */}
          <div className="section-title">{t.forecast7Day}</div>
          <div className="forecast-scroll">
            {weather.forecast.map((day) => (
              <div className="forecast-card" key={day.date}>
                <div className="forecast-date">{new Date(day.date + 'T00:00:00').toLocaleDateString(
                  language === 'ta' ? 'ta-IN' : 
                  language === 'hi' ? 'hi-IN' : 
                  language === 'te' ? 'te-IN' : 'en-IN', 
                  { weekday:'short', month:'short', day:'numeric' }
                )}</div>
                <div className="forecast-icon">{day.icon}</div>
                <div className="forecast-temp">
                  <span style={{ color:'var(--red)' }}>{day.temp_max}°</span>
                  <span style={{ color:'var(--muted)' }}> / {day.temp_min}°</span>
                </div>
                <div className="forecast-rain">💧 {day.rain}mm</div>
                <div className="text-xs text-muted" style={{ marginTop:'0.25rem' }}>{day.description}</div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
