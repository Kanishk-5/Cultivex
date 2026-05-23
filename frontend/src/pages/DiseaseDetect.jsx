import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Scan, Upload, X, ChevronDown, ChevronUp, AlertTriangle, CheckCircle, Leaf } from 'lucide-react';
import { diseaseAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const CROPS = ['Tomato','Potato','Pepper','Apple','Corn','Grape','Orange','Peach','Strawberry','Cherry','Blueberry','Raspberry','Soybean','Squash','Unknown'];

function AccordionItem({ title, children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="accordion-item">
      <div className="accordion-header" onClick={() => setOpen(!open)}>
        {title} {open ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
      </div>
      {open && <div className="accordion-body">{children}</div>}
    </div>
  );
}

export default function DiseaseDetect() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [file, setFile]         = useState(null);
  const [preview, setPreview]   = useState(null);
  const [cropType, setCropType] = useState('Unknown');
  const [loading, setLoading]   = useState(false);
  const [result, setResult]     = useState(null);
  const [error, setError]       = useState('');

  const onDrop = useCallback((accepted) => {
    if (!accepted.length) return;
    const f = accepted[0];
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
    setError('');
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 5 * 1024 * 1024,
    multiple: false,
  });

  const clearImage = () => { setFile(null); setPreview(null); setResult(null); };

  const analyze = async () => {
    if (!file) return;
    setError(''); setLoading(true);
    try {
      const fd = new FormData();
      fd.append('image', file);
      fd.append('crop_type', cropType);
      fd.append('lang', language);
      const resp = await diseaseAPI.detect(fd);
      setResult(resp.data);
    } catch (err) {
      setError(err.response?.data?.detail || t.error);
    } finally { setLoading(false); }
  };

  const severityColor = (conf) => {
    if (!conf) return 'var(--muted)';
    if (conf >= 80) return 'var(--red)';
    if (conf >= 50) return 'var(--amber)';
    return 'var(--green)';
  };

  return (
    <div className="page-body">
      <div className="page-header">
        <h1>🔬 {t.diseaseDetect}</h1>
        <p>{t.diseaseDetectDesc}</p>
      </div>

      <div className="two-panel">
        {/* ── Upload Panel ─────────────────────────────── */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div className="card">
            {!preview ? (
              <div {...getRootProps()} className={`dropzone${isDragActive ? ' active' : ''}`} id="image-dropzone">
                <input {...getInputProps()} id="image-input" />
                <div className="dropzone-icon"><Upload size={36} /></div>
                <h4>{t.dropPhoto}</h4>
                <p>{t.clickToBrowse}</p>
              </div>
            ) : (
              <div style={{ position: 'relative' }}>
                <img src={preview} alt="Leaf preview" style={{ width: '100%', borderRadius: 'var(--radius)', objectFit: 'cover', maxHeight: '260px' }} />
                <button onClick={clearImage} className="btn btn-secondary btn-sm" style={{ position: 'absolute', top: '0.5rem', right: '0.5rem' }}>
                  <X size={13} /> {t.remove}
                </button>
              </div>
            )}

            <div className="form-group" style={{ marginTop: '1rem' }}>
              <label className="form-label">{t.commodity} ({t.optional})</label>
              <select id="crop-type-select" value={cropType} onChange={(e) => setCropType(e.target.value)}>
                {CROPS.map((c) => <option key={c} value={c}>{t.crops?.[c.toLowerCase()] || c}</option>)}
              </select>
            </div>

            {error && <div className="alert alert-red mt-2">{error}</div>}

            <button
              id="analyze-disease-btn"
              className="btn btn-primary btn-full btn-lg"
              style={{ marginTop: '1rem' }}
              disabled={!file || loading}
              onClick={analyze}
            >
              {loading ? <><span className="spinner" /> {t.analyzing}</> : <><Scan size={15} /> {t.diseaseDetect}</>}
            </button>
          </div>

          {/* Tips */}
          <div className="card">
            <div className="section-title">📸 {t.photoTips}</div>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {[t.tip1, t.tip2, t.tip3, t.tip4].map((ti) => (
                <li key={ti} className="text-sm text-muted flex items-center gap-1">
                  <span style={{ color: 'var(--green)', fontSize: '0.8rem' }}>✓</span> {ti}
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* ── Result Panel ────────────────────────────── */}
        <div>
          {!result ? (
            <div className="card" style={{ textAlign: 'center', padding: '3rem 2rem', color: 'var(--muted)' }}>
              <Scan size={48} style={{ opacity: 0.2, margin: '0 auto 1rem' }} />
              <p>{t.analyzeInstruction}</p>
            </div>
          ) : result.status === 'inconclusive' ? (
            <div className="card" style={{ borderColor: 'rgba(227,179,65,0.3)' }}>
              <div className="flex items-center gap-1" style={{ marginBottom: '0.75rem' }}>
                <AlertTriangle size={18} color="var(--amber)" />
                <h3 style={{ color: 'var(--amber)' }}>{t.inconclusiveResult}</h3>
              </div>
              <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7 }}>{result.message}</p>
              <div className="alert alert-amber mt-2">{t.match}: {result.confidence?.toFixed(1)}%</div>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {/* Disease Result */}
              <div className="card" style={{ borderColor: `${severityColor(result.confidence)}44` }}>
                <div className="flex items-center gap-1 mb-2">
                  <CheckCircle size={15} color={severityColor(result.confidence)} />
                  <span className="text-xs" style={{ textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--muted)', fontWeight: 600 }}>
                    {result.confidence >= 80 ? t.highSeverity : result.confidence >= 50 ? t.moderateSeverity : t.lowSeverity} {t.detected}
                  </span>
                </div>
                <div style={{ fontSize: '1.25rem', fontWeight: 700, lineHeight: 1.3 }}>
                  {(() => {
                    const [p, d] = result.disease.split(': ');
                    if (d) {
                      return `${t.crops?.[p.toLowerCase()] || p}: ${d}`;
                    }
                    return result.disease;
                  })()}
                </div>
                <div style={{ color: severityColor(result.confidence), fontWeight: 700, fontSize: '1.1rem', marginTop: '0.4rem' }}>
                  {result.confidence.toFixed(1)}% {t.match}
                </div>
                <div className="confidence-bar" style={{ marginTop: '0.75rem' }}>
                  <div className="confidence-bar-fill" style={{ width: `${result.confidence}%`, background: severityColor(result.confidence) }} />
                </div>
              </div>

              {/* Top 3 */}
              {result.top_3 && (
                <div className="card">
                  <div className="section-title" style={{ marginBottom: '0.75rem' }}>{t.possibleAlternatives}</div>
                  {result.top_3.map((item, i) => (
                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.6rem' }}>
                      <span className="text-xs font-bold text-muted" style={{ minWidth: '1.5rem' }}>#{i + 1}</span>
                      <span style={{ flex: 1, fontSize: '0.8rem' }}>
                        {(() => {
                          const [p, d] = item.disease.split(': ');
                          if (d) {
                            return `${t.crops?.[p.toLowerCase()] || p}: ${d}`;
                          }
                          return item.disease;
                        })()}
                      </span>
                      <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)' }}>{item.confidence.toFixed(1)}%</span>
                    </div>
                  ))}
                </div>
              )}

              {/* Treatment Accordion */}
              {result.treatment && (
                <div className="card p-0">
                  <div style={{ padding: '0.85rem 1rem', borderBottom: '1px solid var(--border)' }}>
                    <h4>💊 {t.treatmentRecs}</h4>
                  </div>
                  <div className="accordion">
                    <AccordionItem title={`🌿 ${t.organicTreatment}`}>
                      {result.treatment.organic_treatment}
                    </AccordionItem>
                    <AccordionItem title={`🧪 ${t.chemicalTreatment}`}>
                      {result.treatment.chemical_treatment}
                    </AccordionItem>
                    <AccordionItem title={`🛡️ ${t.preventionTips}`}>
                      {result.treatment.prevention_tips}
                    </AccordionItem>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
