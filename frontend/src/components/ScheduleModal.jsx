import React, { useState } from 'react';
import { X, Clock, Calendar, Globe, Repeat, Users, Radio, MapPin, Languages } from 'lucide-react';
import { campaignService } from '../services/campaignService';

export const ScheduleModal = ({ isOpen, onClose, campaign, onSuccess }) => {
  const [scheduledDate, setScheduledDate] = useState('');
  const [hour, setHour] = useState('12');
  const [minute, setMinute] = useState('00');
  const [ampm, setAmpm] = useState('PM');
  const [timezone, setTimezone] = useState('Asia/Kolkata');
  const [frequency, setFrequency] = useState('One Time');
  const [priority, setPriority] = useState(campaign?.priority || 'MEDIUM');
  const [scheduledLanguage, setScheduledLanguage] = useState('');
  const [scheduledRegion, setScheduledRegion] = useState('');
  const [selectedAudiences, setSelectedAudiences] = useState([]);
  const [selectedChannels, setSelectedChannels] = useState({
    Email: true,
    SMS: true,
    WhatsApp: true,
    'Push Notification': false,
    'Web Broadcast': false
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const AUDIENCE_OPTIONS = [
    'General Public', 'Students', 'School Students', 'College Students',
    'Teachers & Educators', 'Working Professionals', 'Government Employees',
    'Farmers', 'Senior Citizens', 'Parents & Families', 'Women & Children',
    'Rural Communities', 'Urban Communities', 'Community Leaders',
    'Low-Literacy Audience', 'People with Disabilities', 'Healthcare Workers',
    'Business Owners', 'Job Seekers', 'Youth'
  ];

  if (!isOpen || !campaign) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!scheduledDate) return;
    
    const activeChannels = Object.keys(selectedChannels).filter(ch => selectedChannels[ch]);
    if (activeChannels.length === 0) {
      setErrorMsg('At least one channel must be selected.');
      return;
    }
    
    setIsSubmitting(true);
    setErrorMsg('');
    try {
      let h = parseInt(hour, 10);
      if (ampm === 'PM' && h < 12) h += 12;
      if (ampm === 'AM' && h === 12) h = 0;
      const timeStr = `${h.toString().padStart(2, '0')}:${minute}:00`;
      const dateObj = new Date(`${scheduledDate}T${timeStr}`);
      
      const payload = {
        scheduled_at: dateObj.toISOString(),
        timezone: timezone,
        frequency: frequency,
        target_channels: activeChannels,
        priority: priority,
        target_audiences: selectedAudiences,
        scheduled_language: scheduledLanguage || undefined,
        scheduled_region: scheduledRegion || undefined
      };
      
      await campaignService.scheduleCampaign(campaign.id, payload);
      if (onSuccess) onSuccess();
      onClose();
    } catch (err) {
      console.error(err);
      setErrorMsg(err.response?.data?.detail || 'Failed to schedule campaign');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleChannelToggle = (channel) => {
    setSelectedChannels(prev => ({
      ...prev,
      [channel]: !prev[channel]
    }));
  };

  const handleAudienceToggle = (aud) => {
    setSelectedAudiences(prev => 
      prev.includes(aud) ? prev.filter(a => a !== aud) : [...prev, aud]
    );
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm">
      <div className="bg-white border border-slate-200 w-full max-w-lg rounded-2xl shadow-2xl overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-slate-50">
          <div className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-blue-600" />
            <h2 className="text-lg font-bold text-slate-900">Schedule Campaign</h2>
          </div>
          <button onClick={onClose} className="text-slate-500 hover:text-slate-800">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
          <div className="bg-blue-50/50 border border-blue-100 p-3 rounded-xl mb-2">
             <p className="text-sm font-bold text-blue-900">Campaign Name: {campaign.name || campaign.title}</p>
             <p className="text-xs text-blue-700 flex items-center gap-1 mt-1">
               <Users className="w-3.5 h-3.5" /> Est. Audience Reach: {(campaign.total_audience_count || 0).toLocaleString()} recipients
             </p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <Calendar className="w-4 h-4 text-slate-500" /> Date
              </label>
              <input
                type="date"
                required
                value={scheduledDate}
                onChange={e => setScheduledDate(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <Clock className="w-4 h-4 text-slate-500" /> Time
              </label>
              <div className="flex gap-1.5">
                <select
                  value={hour}
                  onChange={e => setHour(e.target.value)}
                  className="bg-white border border-slate-200 rounded-xl px-2 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500 flex-1 appearance-none text-center"
                >
                  {Array.from({ length: 12 }, (_, i) => i + 1).map(h => (
                    <option key={h} value={h.toString().padStart(2, '0')}>
                      {h.toString().padStart(2, '0')}
                    </option>
                  ))}
                </select>
                <span className="text-slate-500 flex items-center font-bold">:</span>
                <select
                  value={minute}
                  onChange={e => setMinute(e.target.value)}
                  className="bg-white border border-slate-200 rounded-xl px-2 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500 flex-1 appearance-none text-center"
                >
                  {Array.from({ length: 60 }, (_, i) => i).map(m => (
                    <option key={m} value={m.toString().padStart(2, '0')}>
                      {m.toString().padStart(2, '0')}
                    </option>
                  ))}
                </select>
                <select
                  value={ampm}
                  onChange={e => setAmpm(e.target.value)}
                  className="bg-white border border-slate-200 rounded-xl px-2 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500 flex-1 appearance-none text-center"
                >
                  <option value="AM">AM</option>
                  <option value="PM">PM</option>
                </select>
              </div>
            </div>
            
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <Globe className="w-4 h-4 text-slate-500" /> Timezone
              </label>
              <select
                value={timezone}
                onChange={e => setTimezone(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="Asia/Kolkata">Asia/Kolkata</option>
                <option value="UTC">UTC</option>
                <option value="America/New_York">America/New_York</option>
                <option value="Europe/London">Europe/London</option>
                <option value="Asia/Singapore">Asia/Singapore</option>
                <option value="Asia/Dubai">Asia/Dubai</option>
                <option value="Asia/Tokyo">Asia/Tokyo</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <Repeat className="w-4 h-4 text-slate-500" /> Frequency
              </label>
              <select
                value={frequency}
                onChange={e => setFrequency(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="One Time">One Time</option>
                <option value="Daily">Daily</option>
                <option value="Weekly">Weekly</option>
                <option value="Monthly">Monthly</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">
                Priority
              </label>
              <select
                value={priority}
                onChange={e => setPriority(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="EMERGENCY">Emergency</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <Languages className="w-4 h-4 text-slate-500" /> Language
              </label>
              <select
                value={scheduledLanguage}
                onChange={e => setScheduledLanguage(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="">Any Language</option>
                <option value="en">English</option>
                <option value="hi">Hindi</option>
                <option value="ta">Tamil</option>
                <option value="te">Telugu</option>
                <option value="mr">Marathi</option>
                <option value="bn">Bengali</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
                <MapPin className="w-4 h-4 text-slate-500" /> Location (Region)
              </label>
              <select
                value={scheduledRegion}
                onChange={e => setScheduledRegion(e.target.value)}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="">Any Region</option>
                <option value="Delhi">Delhi</option>
                <option value="Maharashtra">Maharashtra</option>
                <option value="Karnataka">Karnataka</option>
                <option value="Tamil Nadu">Tamil Nadu</option>
                <option value="Telangana">Telangana</option>
                <option value="Andhra Pradesh">Andhra Pradesh</option>
                <option value="West Bengal">West Bengal</option>
              </select>
            </div>

            <div className="col-span-2">
              <div className="flex items-center justify-between mb-2">
                <label className="block text-xs font-semibold text-slate-700 uppercase flex items-center gap-1.5">
                  <Users className="w-4 h-4 text-slate-500" /> Audience Selection
                </label>
                <button
                  type="button"
                  onClick={() => setSelectedAudiences(
                    selectedAudiences.length === AUDIENCE_OPTIONS.length ? [] : [...AUDIENCE_OPTIONS]
                  )}
                  className="text-xs font-medium text-blue-600 hover:text-blue-700 hover:underline"
                >
                  {selectedAudiences.length === AUDIENCE_OPTIONS.length ? 'Deselect All' : 'Select All'}
                </button>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 mt-2 max-h-40 overflow-y-auto p-2 bg-slate-50 border border-slate-200 rounded-xl">
                {AUDIENCE_OPTIONS.map(aud => (
                  <label key={aud} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={selectedAudiences.includes(aud)}
                      onChange={() => handleAudienceToggle(aud)}
                      className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="text-xs font-medium text-slate-700">{aud}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
          
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
              <Radio className="w-4 h-4 text-slate-500" /> Communication Channels
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {Object.keys(selectedChannels).map(ch => (
                <label key={ch} className="flex items-center gap-2 bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg cursor-pointer hover:bg-slate-100 transition-colors">
                  <input
                    type="checkbox"
                    checked={selectedChannels[ch]}
                    onChange={() => handleChannelToggle(ch)}
                    className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm font-medium text-slate-700">{ch}</span>
                </label>
              ))}
            </div>
          </div>

          {errorMsg && (
            <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs font-semibold text-red-600">
              {errorMsg}
            </div>
          )}

          <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-500 hover:text-slate-800 bg-slate-100 hover:bg-slate-200"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting || !scheduledDate}
              className="px-5 py-2 rounded-xl text-sm font-bold text-white bg-blue-600 hover:bg-blue-700 shadow-lg shadow-blue-200 disabled:opacity-50"
            >
              {isSubmitting ? 'Scheduling...' : 'Schedule Campaign'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

