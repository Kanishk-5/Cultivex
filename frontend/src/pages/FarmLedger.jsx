import React, { useEffect, useState } from 'react';
import { Plus, Trash2, TrendingUp, TrendingDown, DollarSign } from 'lucide-react';
import { ledgerAPI } from '../api/client';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';

const CROPS = ['rice','maize','chickpea','kidneybeans','pigeonpeas','mungbean','blackgram','lentil','banana','mango','tomato','potato','cotton','jute','other'];

const today = () => new Date().toISOString().split('T')[0];

export default function FarmLedger() {
  const { language } = useSettingsStore();
  const t = useTranslation(language);
  const [entries, setEntries] = useState([]);
  const [summary, setSummary] = useState({ income:0, expense:0, net_profit:0 });
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading]   = useState(false);
  const [form, setForm] = useState({ entry_type:'income', amount:'', crop:'', description:'', entry_date:today() });

  const loadData = () => {
    ledgerAPI.list().then((r) => setEntries(r.data)).catch(() => {});
    ledgerAPI.summary().then((r) => setSummary(r.data)).catch(() => {});
  };

  useEffect(() => { loadData(); }, []);

  const update = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!form.amount) return;
    setLoading(true);
    try {
      await ledgerAPI.add({ ...form, amount: parseFloat(form.amount) });
      setForm({ entry_type:'income', amount:'', crop:'', description:'', entry_date:today() });
      setShowForm(false);
      loadData();
    } catch(err) { console.error(err); }
    finally { setLoading(false); }
  };

  const handleDelete = async (id) => {
    if (!confirm(t.deleteConfirm)) return;
    await ledgerAPI.delete(id);
    loadData();
  };

  return (
    <div className="page-body">
      <div className="flex items-center justify-between" style={{marginBottom:'1.5rem'}}>
        <div className="page-header" style={{marginBottom:0}}>
          <h1>📒 {t.farmLedger}</h1>
          <p>{t.ledgerDesc}</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)} id="add-entry-btn">
          <Plus size={14} /> {showForm ? t.cancel : t.addEntry}
        </button>
      </div>

      {/* Summary Cards */}
      <div style={{display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:'1rem', marginBottom:'1.5rem'}}>
        {[
          { label: t.totalIncome,  value:summary.income,     color:'var(--green)', bg:'var(--green-dim)', icon:TrendingUp },
          { label: t.totalExpense, value:summary.expense,    color:'var(--red)',   bg:'var(--red-dim)',   icon:TrendingDown },
          { label: t.netProfit,    value:summary.net_profit, color: summary.net_profit >= 0 ? 'var(--green)' : 'var(--red)', bg:'var(--card)', icon:DollarSign },
        ].map(({ label, value, color, bg, icon:Icon }) => (
          <div className="stat-card" key={label} style={{background:bg}}>
            <div className="stat-icon" style={{background:'var(--card)',color}}><Icon size={18} /></div>
            <div>
              <div className="stat-value" style={{color}}>₹{Math.abs(value).toLocaleString()}</div>
              <div className="stat-label">{label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Add Entry Form */}
      {showForm && (
        <div className="card" style={{marginBottom:'1.5rem', borderColor:'rgba(63,185,80,0.3)'}}>
          <h3 style={{marginBottom:'1rem'}}>{t.newEntry}</h3>
          <form onSubmit={handleAdd}>
            <div className="form-grid-2" style={{gap:'0.85rem', marginBottom:'0.85rem'}}>
              <div className="form-group">
                <label className="form-label">{t.type}</label>
                <select id="entry-type-select" value={form.entry_type} onChange={update('entry_type')}>
                  <option value="income">💰 {t.income}</option>
                  <option value="expense">💸 {t.expense}</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">{t.amount} (₹)</label>
                <input id="entry-amount" type="number" min="0" step="0.01" value={form.amount} onChange={update('amount')} placeholder="5000" required />
              </div>
              <div className="form-group">
                <label className="form-label">{t.commodity}</label>
                <select id="entry-crop" value={form.crop} onChange={update('crop')}>
                  <option value="">{t.selectCrop}</option>
                  {CROPS.map((c)=><option key={c} value={c}>{t.crops?.[c] || c}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">{t.date}</label>
                <input id="entry-date" type="date" value={form.entry_date} onChange={update('entry_date')} />
              </div>
              <div className="form-group" style={{gridColumn:'1 / -1'}}>
                <label className="form-label">{t.description}</label>
                <input id="entry-desc" type="text" value={form.description} onChange={update('description')} placeholder={t.ledgerPlaceholder} />
              </div>
            </div>
            <button id="save-entry-btn" type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? <span className="spinner" /> : <><Plus size={13} /> {t.saveEntry}</>}
            </button>
          </form>
        </div>
      )}

      {/* Ledger Table */}
      <div className="card">
        <div className="table-wrapper">
          <table>
            <thead>
              <tr><th>{t.date}</th><th>{t.type}</th><th>{t.commodity}</th><th>{t.description}</th><th>{t.amount} (₹)</th><th></th></tr>
            </thead>
            <tbody>
              {entries.length === 0 ? (
                <tr><td colSpan={6} style={{textAlign:'center', padding:'2rem', color:'var(--muted)'}}>{t.noEntries}</td></tr>
              ) : entries.map((e) => (
                <tr key={e.id}>
                  <td className="text-xs text-muted">{e.entry_date}</td>
                  <td>
                    <span className={`badge ${e.entry_type === 'income' ? 'badge-green' : 'badge-red'}`}>
                      {e.entry_type === 'income' ? `↑ ${t.income}` : `↓ ${t.expense}`}
                    </span>
                  </td>
                  <td style={{textTransform:'capitalize'}}>{t.crops?.[e.crop] || e.crop || '—'}</td>
                  <td className="text-xs text-muted">{e.description || '—'}</td>
                  <td style={{fontWeight:600, color: e.entry_type === 'income' ? 'var(--green)' : 'var(--red)'}}>
                    {e.entry_type === 'income' ? '+' : '-'}₹{parseFloat(e.amount).toLocaleString()}
                  </td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(e.id)}><Trash2 size={12} /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
