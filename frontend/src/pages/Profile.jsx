import React, { useState } from 'react';
import { User, Mail, Phone, MapPin, Tractor, Globe, Save, Edit2, CheckCircle } from 'lucide-react';
import { useAuthStore } from '../store/auth';
import { useSettingsStore } from '../store/settings';
import { useTranslation } from '../translations';
import axios from 'axios';

export default function Profile() {
  const { user, setUser } = useAuthStore();
  const { language } = useSettingsStore();
  const t = useTranslation(language);

  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    email: user?.email || '',
    location: user?.location || '',
    farm_size_acres: user?.farm_size_acres || '',
    preferred_language: user?.preferred_language || 'en'
  });
  const [status, setStatus] = useState({ type: '', message: '' });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setStatus({ type: '', message: '' });

    try {
      const token = localStorage.getItem('access_token');
      const response = await axios.patch('http://localhost:8000/api/v1/auth/me', formData, {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      setUser(response.data);
      setIsEditing(false);
      setStatus({ type: 'success', message: t.profileUpdated || 'Profile updated successfully!' });
    } catch (err) {
      console.error(err);
      setStatus({ type: 'error', message: t.updateError || 'Failed to update profile.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container fade-in">
      <div className="page-header">
        <h1 className="flex items-center gap-2">
          <User className="text-primary" /> {t.profile || 'Profile'}
        </h1>
        <p className="text-muted">{t.manageProfile || 'Manage your personal and farm information'}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="md:col-span-1">
          <div className="glass-card flex flex-column items-center text-center p-8">
            <div className="avatar w-24 h-24 text-3xl mb-4">
              {user?.name?.charAt(0).toUpperCase() || 'F'}
            </div>
            <h2 className="text-xl font-bold">{user?.name}</h2>
            <p className="text-muted text-sm mb-4">{t.farmer}</p>
            
            <div className="w-full border-t border-glass pt-4 mt-2">
              <div className="flex justify-between text-sm mb-2">
                <span className="text-muted">{t.activeSince || 'Member Since'}</span>
                <span>{new Date(user?.created_at).toLocaleDateString()}</span>
              </div>
            </div>
            
            {!isEditing && (
              <button 
                className="btn btn-primary w-full mt-6 flex items-center justify-center gap-2"
                onClick={() => setIsEditing(true)}
              >
                <Edit2 size={16} /> {t.editProfile || 'Edit Profile'}
              </button>
            )}
          </div>
        </div>

        {/* Details Card */}
        <div className="md:col-span-2">
          <form onSubmit={handleSubmit} className="glass-card p-6">
            <h3 className="text-lg font-semibold mb-6 flex items-center gap-2">
              <CheckCircle className="text-primary" size={20} /> {t.personalDetails || 'Personal Details'}
            </h3>

            {status.message && (
              <div className={`alert alert-${status.type === 'success' ? 'success' : 'danger'} mb-6`}>
                {status.message}
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <User size={14} className="text-primary" /> {t.fullName || 'Full Name'}
                </label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  disabled={!isEditing}
                  className="form-control"
                  required
                />
              </div>

              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <Mail size={14} className="text-primary" /> {t.emailAddress || 'Email Address'}
                </label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  disabled={!isEditing}
                  className="form-control"
                />
              </div>

              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <Phone size={14} className="text-primary" /> {t.phoneNumber || 'Phone Number'}
                </label>
                <input
                  type="text"
                  value={user?.phone}
                  disabled
                  className="form-control bg-glass opacity-50 cursor-not-allowed"
                  title="Phone number cannot be changed"
                />
              </div>

              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <MapPin size={14} className="text-primary" /> {t.location || 'Location'}
                </label>
                <input
                  type="text"
                  name="location"
                  value={formData.location}
                  onChange={handleChange}
                  disabled={!isEditing}
                  className="form-control"
                />
              </div>
            </div>

            <h3 className="text-lg font-semibold mt-8 mb-6 flex items-center gap-2 border-t border-glass pt-6">
              <Tractor className="text-primary" size={20} /> {t.farmDetails || 'Farm Details'}
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <Tractor size={14} className="text-primary" /> {t.farmSize || 'Farm Size (Acres)'}
                </label>
                <input
                  type="number"
                  step="0.1"
                  name="farm_size_acres"
                  value={formData.farm_size_acres}
                  onChange={handleChange}
                  disabled={!isEditing}
                  className="form-control"
                />
              </div>

              <div className="form-group">
                <label className="flex items-center gap-2 mb-2">
                  <Globe size={14} className="text-primary" /> {t.preferredLanguage || 'Preferred Language'}
                </label>
                <select
                  name="preferred_language"
                  value={formData.preferred_language}
                  onChange={handleChange}
                  disabled={!isEditing}
                  className="form-control"
                >
                  <option value="en">English</option>
                  <option value="ta">Tamil</option>
                  <option value="hi">Hindi</option>
                  <option value="te">Telugu</option>
                </select>
              </div>
            </div>

            {isEditing && (
              <div className="flex gap-4 mt-8 pt-6 border-t border-glass">
                <button 
                  type="submit" 
                  className="btn btn-primary flex items-center gap-2"
                  disabled={loading}
                >
                  <Save size={18} /> {loading ? t.analyzing : t.saveProfile || 'Save Profile'}
                </button>
                <button 
                  type="button" 
                  className="btn btn-outline"
                  onClick={() => {
                    setIsEditing(false);
                    setFormData({
                      name: user?.name || '',
                      email: user?.email || '',
                      location: user?.location || '',
                      farm_size_acres: user?.farm_size_acres || '',
                      preferred_language: user?.preferred_language || 'en'
                    });
                  }}
                >
                  {t.cancel}
                </button>
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  );
}
