import React, { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { marketAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const CROPS = ['rice','maize','chickpea','kidneybeans','pigeonpeas','mothbeans','mungbean','blackgram','lentil','pomegranate','banana','mango','grapes','watermelon','muskmelon','apple','orange','papaya','coconut','cotton','jute','coffee'];
const REGIONS = ['All','North India','South India','West India','East India','Central India','Northeast India'];

const TrendIcon = ({ t }) => {
  if (t?.startsWith('↑')) return <TrendingUp size={14} color="var(--green)" />;
  if (t?.startsWith('↓')) return <TrendingDown size={14} color="var(--red)" />;
  return <Minus size={14} color="var(--muted)" />;
};

export default function MarketPrices() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [allPrices, setAllPrices]   = useState([]);
  const [selected, setSelected]     = useState('rice');
  const [region, setRegion]         = useState('All');
  const [cropData, setCropData]     = useState(null);
  const [trendData, setTrendData]   = useState([]);
  const [loading, setLoading]       = useState(false);

  useEffect(() => {
    marketAPI.overview().then((r) => setAllPrices(r.data)).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    Promise.all([marketAPI.crop(selected, region), marketAPI.trend(selected, 30)])
      .then(([cResp, tResp]) => { setCropData(cResp.data); setTrendData(tResp.data.trend || []); })
      .finally(() => setLoading(false));
  }, [selected, region]);

  return (
    <div className="page-body">
      <div className="page-header">
        <h1>📈 {t.marketPrices}</h1>
        <p>{t.marketTrends}</p>
      </div>

      {/* Controls */}
      <div style={{ display:'flex', gap:'1rem', marginBottom:'1.5rem', flexWrap:'wrap' }}>
        <select value={selected} onChange={(e)=>setSelected(e.target.value)} style={{width:'auto', minWidth:'160px'}} id="crop-select-market">
          {CROPS.map((c)=><option key={c} value={c}>{t.crops?.[c] || c}</option>)}
        </select>
        <select value={region} onChange={(e)=>setRegion(e.target.value)} style={{width:'auto', minWidth:'160px'}} id="region-select">
          {REGIONS.map((r)=><option key={r} value={r}>{t.regions?.[r.toLowerCase().replace(' ', '')] || r}</option>)}
        </select>
      </div>

      {/* Selected Crop Price Card */}
      {cropData && (
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr 1fr', gap:'1rem', marginBottom:'1.5rem' }}>
          {[
            { label: t.minPrice, value:`₹${cropData.min_price.toLocaleString()}`, sub: t.priceUnit, color:'var(--blue)' },
            { label: t.maxPrice, value:`₹${cropData.max_price.toLocaleString()}`, sub: t.priceUnit, color:'var(--red)' },
            { label: t.modalPrice, value:`₹${cropData.modal_price.toLocaleString()}`, sub: t.priceUnit, color:'var(--green)' },
            { label: t.trend, value:<span style={{display:'flex',alignItems:'center',gap:'0.4rem'}}><TrendIcon t={cropData.trend}/>{cropData.trend}</span>, sub:`${cropData.trend_pct > 0 ? '+' : ''}${cropData.trend_pct}%`, color:'var(--text)' },
          ].map(({ label, value, sub, color }) => (
            <div className="card" key={label} style={{textAlign:'center'}}>
              <div className="text-xs text-muted mb-1">{label}</div>
              <div style={{fontSize:'1.3rem', fontWeight:700, color, display:'flex', alignItems:'center', justifyContent:'center'}}>{value}</div>
              <div className="text-xs text-muted">{sub}</div>
            </div>
          ))}
        </div>
      )}

      {/* Price Trend Chart */}
      {trendData.length > 0 && (
        <div className="card" style={{marginBottom:'1.5rem'}}>
          <h3 style={{marginBottom:'1rem'}}>{t.trend30Day} — <span style={{textTransform:'capitalize', color:'var(--green)'}}>{t.crops?.[selected] || selected}</span></h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="date" tick={{fill:'var(--muted)', fontSize:11}} tickFormatter={(d)=>d.slice(5)} interval={4} />
              <YAxis tick={{fill:'var(--muted)', fontSize:11}} tickFormatter={(v)=>`₹${v.toLocaleString()}`} width={70} />
              <Tooltip contentStyle={{background:'var(--card)', border:'1px solid var(--border)', borderRadius:6, color:'var(--text)'}}
                formatter={(v)=>[`₹${v.toLocaleString()}/${t.priceUnit}`, t.price]} labelFormatter={(l)=>`${t.date}: ${l}`} />
              <Line type="monotone" dataKey="price" stroke="var(--green)" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* All Crops Table */}
      <div className="card">
        <h3 style={{marginBottom:'1rem'}}>{t.allCrops} {t.overview}</h3>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>{t.commodity}</th><th>{t.minPrice} (₹/q)</th><th>{t.maxPrice} (₹/q)</th><th>{t.modalPrice} (₹/q)</th><th>{t.trend}</th><th>{t.date}</th>
              </tr>
            </thead>
            <tbody>
              {allPrices.map((row) => (
                <tr key={row.crop} onClick={()=>setSelected(row.crop)} style={{cursor:'pointer'}}>
                  <td style={{textTransform:'capitalize', fontWeight:600}}>{t.crops?.[row.crop] || row.crop}</td>
                  <td style={{color:'var(--blue)'}}>{row.min_price?.toLocaleString()}</td>
                  <td style={{color:'var(--red)'}}>{row.max_price?.toLocaleString()}</td>
                  <td style={{color:'var(--green)', fontWeight:600}}>{row.modal_price?.toLocaleString()}</td>
                  <td><span style={{display:'flex',alignItems:'center',gap:'0.3rem'}}><TrendIcon t={row.trend}/><span style={{fontSize:'0.8rem'}}>{row.trend}</span></span></td>
                  <td className="text-xs text-muted">{row.date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
