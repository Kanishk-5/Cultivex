import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Leaf, Eye, EyeOff, Phone, Lock, User, MapPin } from 'lucide-react';
import { authAPI } from '../api/client';
import { useAuthStore } from '../store/auth';

export default function Login() {
  const navigate = useNavigate();
  const { setAuth } = useAuthStore();
  const [tab, setTab] = useState('login');
  const [loading, setLoading] = useState(false);
  const [showPass, setShowPass] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ name: '', phone: '', password: '', location: '' });

  const update = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      let resp;
      if (tab === 'login') {
        resp = await authAPI.login({ phone: form.phone, password: form.password });
      } else {
        resp = await authAPI.register({ name: form.name, phone: form.phone, password: form.password, location: form.location });
      }
      const { access_token, refresh_token } = resp.data;
      
      // Save tokens immediately so subsequent API calls (like .me()) include them
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('refresh_token', refresh_token);

      // fetch user profile
      const meResp = await authAPI.me();
      setAuth(meResp.data, access_token, refresh_token);
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.response?.data?.detail || 'Something went wrong. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-card">
        {/* Logo */}
        <div className="login-logo">
          <div className="logo-icon"><Leaf size={20} /></div>
          <div>
            <div style={{ fontSize: '1.2rem', fontWeight: 700 }}>Cultivex</div>
            <div className="text-xs text-muted">Smart Crop Advisory System</div>
          </div>
        </div>

        {/* Tabs */}
        <div className="tab-group">
          <button className={`tab-btn${tab === 'login' ? ' active' : ''}`} onClick={() => { setTab('login'); setError(''); }}>Sign In</button>
          <button className={`tab-btn${tab === 'register' ? ' active' : ''}`} onClick={() => { setTab('register'); setError(''); }}>Register</button>
        </div>

        {error && (
          <div className="alert alert-red mb-2" style={{ marginBottom: '1rem' }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
          {tab === 'register' && (
            <>
              <div className="form-group">
                <label className="form-label">Full Name</label>
                <div style={{ position: 'relative' }}>
                  <User size={14} style={{ position: 'absolute', left: '0.7rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--muted)' }} />
                  <input id="reg-name" type="text" placeholder="Ramesh Kumar" value={form.name} onChange={update('name')} required style={{ paddingLeft: '2.1rem' }} />
                </div>
              </div>
              <div className="form-group">
                <label className="form-label">Location (optional)</label>
                <div style={{ position: 'relative' }}>
                  <MapPin size={14} style={{ position: 'absolute', left: '0.7rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--muted)' }} />
                  <input id="reg-location" type="text" placeholder="Pune, Maharashtra" value={form.location} onChange={update('location')} style={{ paddingLeft: '2.1rem' }} />
                </div>
              </div>
            </>
          )}

          <div className="form-group">
            <label className="form-label">Phone Number</label>
            <div style={{ position: 'relative' }}>
              <Phone size={14} style={{ position: 'absolute', left: '0.7rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--muted)' }} />
              <input id="login-phone" type="tel" placeholder="9876543210" value={form.phone} onChange={update('phone')} required style={{ paddingLeft: '2.1rem' }} />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Password</label>
            <div style={{ position: 'relative' }}>
              <Lock size={14} style={{ position: 'absolute', left: '0.7rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--muted)' }} />
              <input
                id="login-password"
                type={showPass ? 'text' : 'password'}
                placeholder="••••••••"
                value={form.password}
                onChange={update('password')}
                required
                style={{ paddingLeft: '2.1rem', paddingRight: '2.4rem' }}
              />
              <button type="button" onClick={() => setShowPass(!showPass)}
                style={{ position: 'absolute', right: '0.7rem', top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', color: 'var(--muted)', cursor: 'pointer', padding: 0 }}>
                {showPass ? <EyeOff size={14} /> : <Eye size={14} />}
              </button>
            </div>
          </div>

          <button id="login-submit" type="submit" className="btn btn-primary btn-full btn-lg" disabled={loading} style={{ marginTop: '0.5rem' }}>
            {loading ? <span className="spinner" /> : (tab === 'login' ? 'Sign In' : 'Create Account')}
          </button>
        </form>

        <p className="text-xs text-muted" style={{ textAlign: 'center', marginTop: '1.25rem' }}>
          Built for India's small & marginal farmers 🌾
        </p>
      </div>
    </div>
  );
}
