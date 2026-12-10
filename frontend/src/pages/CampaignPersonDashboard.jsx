import React, { useState } from 'react';
import {
  Users,
  Radio,
  Globe2,
  CheckCircle2,
  Plus,
  ArrowUpRight,
  TrendingUp,
  Activity,
  Zap
} from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import { StatCard } from '../components/StatCard';
import { CampaignModal } from '../components/CampaignModal';
import { useAnalytics } from '../hooks/useAnalytics';
import { useCampaigns } from '../hooks/useCampaigns';
import { useAuth } from '../hooks/useAuth';
import { campaignService } from '../services/campaignService';






export const CampaignPersonDashboard = () => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { summary, channels, languages, isLoading } = useAnalytics();
  const { campaigns, createCampaign, isCreating } = useCampaigns();

  const languagePieData = (languages || []).map((lang, index) => ({
    name: lang.language,
    value: lang.messages_count,
    color: ['#0066cc', '#00b4d8', '#06b6d4', '#3b82f6', '#6366f1', '#10b981', '#f59e0b', '#ef4444'][index % 8]
  }));


  const { user } = useAuth();

  const handleCreateSubmit = async (data) => {
    try {
      const newCampaign = await createCampaign(data);
      
      if (data.target_channels.includes('Email')) {
        const recipientEmail = user?.email;
        if (!recipientEmail) {
          alert('No email recipients available for this campaign.');
        } else {
          await campaignService.sendChannelEmail({
            campaign_id: newCampaign.id,
            recipient: recipientEmail,
            content: newCampaign.original_text || data.original_text,
            subject: newCampaign.title || data.title
          });
          alert(`Email campaign successfully dispatched to ${recipientEmail}!`);
        }
      }
      
      setIsModalOpen(false);
    } catch (err) {
      console.error('Campaign creation failed:', err);
      alert('Campaign creation or dispatch failed. Check console for details.');
    }
  };

  const dynamicLanguagePieData = (languages || []).map((lang, index) => {
    const colors = ['#0066cc', '#00b4d8', '#06b6d4', '#3b82f6', '#6366f1', '#10b981', '#f59e0b', '#ef4444'];
    return {
      name: lang.language,
      value: lang.messages_count,
      color: colors[index % colors.length]
    };
  });

  return (
    <div className="space-y-8">
      {/* Top Banner Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-3xl border border-slate-200 shadow-sm relative overflow-hidden">
        <div className="relative z-10">
          <div className="flex items-center gap-2 text-slate-900 font-bold text-xs uppercase tracking-widest mb-1">
            <Zap className="w-4 h-4" />
            <span>Public Awareness Command Center</span>
          </div>
          <h1 className="text-2xl lg:text-3xl font-extrabold text-slate-900 tracking-tight">
            AI Multilingual Communication Hub
          </h1>
        </div>
        <div className="flex items-center gap-3 relative z-10">
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-5 py-3 rounded-2xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-100 transition-all duration-300 transform hover:-translate-y-0.5"
          >
            <Plus className="w-4 h-4" />
            <span>Launch New Broadcast</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Total Population Reach"
          value={summary?.total_reach ? summary.total_reach.toLocaleString() : '0'}
          change="+18.4% this week"
          isPositive={true}
          icon={Users}
          color="cyan"
        />
        <StatCard
          title="Active Campaigns"
          value={summary?.active_broadcasts || 0}
          change="4 Dispatched"
          isPositive={true}
          icon={Radio}
          color="blue"
        />
        <StatCard
          title="Primary Indian Languages"
          value={summary?.supported_languages_count || 0}
          change="Real-time AI Stubs"
          isPositive={true}
          icon={Globe2}
          color="emerald"
        />
        <StatCard
          title="Deliverability Success"
          value={`${summary?.avg_deliverability_rate || 0}%`}
          change="+0.4% SLA"
          isPositive={true}
          icon={CheckCircle2}
          color="purple"
        />
      </div>

      {/* Main Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Dissemination Volume Trend (Recharts AreaChart) */}
        <div className="lg:col-span-2 bg-white border border-slate-200 shadow-sm rounded-3xl p-6">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="font-bold text-slate-900 text-base">Broadcast Reach Velocity</h3>
              <p className="text-xs text-slate-500">Cumulative messages delivered per channel today</p>
            </div>
            <div className="flex items-center gap-4 text-xs font-medium">
              <span className="flex items-center gap-1.5 text-blue-400">
                <span className="w-2.5 h-2.5 rounded-full bg-blue-500"></span> SMS
              </span>
              <span className="flex items-center gap-1.5 text-blue-600">
                <span className="w-2.5 h-2.5 rounded-full bg-blue-500"></span> WhatsApp
              </span>
              <span className="flex items-center gap-1.5 text-indigo-400">
                <span className="w-2.5 h-2.5 rounded-full bg-indigo-500"></span> IVR Voice
              </span>
            </div>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={[]} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorWhatsApp" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="colorSMS" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="time" stroke="#64748b" tick={{ fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '12px', color: '#0f172a' }}
                  itemStyle={{ color: '#0f172a' }}
                />
                <Area type="monotone" dataKey="WhatsApp" stroke="#06b6d4" strokeWidth={3} fillOpacity={1} fill="url(#colorWhatsApp)" />
                <Area type="monotone" dataKey="SMS" stroke="#3b82f6" strokeWidth={2} fillOpacity={1} fill="url(#colorSMS)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Language Breakdown Pie Chart */}
        <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-slate-900 text-base mb-1">Language Demographics</h3>
            <p className="text-xs text-slate-500 mb-4">Distribution across Indic translations</p>
            <div className="h-56 w-full relative flex items-center justify-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={dynamicLanguagePieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {dynamicLanguagePieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '10px', color: '#0f172a' }} 
                    itemStyle={{ color: '#0f172a' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="space-y-2 text-xs pt-2 border-t border-slate-200">
            {dynamicLanguagePieData.slice(0, 3).map(item => (
              <div key={item.name} className="flex items-center justify-between text-slate-700">
                <span className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: item.color }}></span>
                  {item.name}
                </span>
                <span className="font-bold text-slate-900">{item.value.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Active Broadcasts Quick List */}
      <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="font-bold text-slate-900 text-base">Active Public Campaigns</h3>
            <p className="text-xs text-slate-500">Currently broadcasting across state channels</p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-700">
            <thead className="bg-slate-50 text-slate-500 uppercase text-[11px] font-semibold border-b border-slate-200">
              <tr>
                <th className="py-3 px-4">Campaign Title</th>
                <th className="py-3 px-4">Category</th>
                <th className="py-3 px-4">Languages</th>
                <th className="py-3 px-4">Channels</th>
                <th className="py-3 px-4">Est. Reach</th>
                <th className="py-3 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {campaigns && campaigns.length > 0 ? (
                campaigns.slice(0, 5).map((c, i) => (
                  <tr key={c.id || i} className="hover:bg-slate-50/50 transition-colors">
                    <td className="py-3.5 px-4 font-semibold text-slate-900">{c.title || c.name}</td>
                    <td className="py-3.5 px-4 text-xs">{c.category || 'General'}</td>
                    <td className="py-3.5 px-4">
                      <div className="flex gap-1 flex-wrap">
                        {(c.target_languages || []).map(l => (
                          <span key={l} className="px-2 py-0.5 bg-slate-200 text-blue-700 rounded text-[10px] font-bold uppercase">{l}</span>
                        ))}
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-xs text-slate-500">{(c.target_channels || []).join(', ')}</td>
                    <td className="py-3.5 px-4 font-bold text-slate-800">{(c.total_audience_count || 0).toLocaleString()}</td>
                    <td className="py-3.5 px-4">
                      <span className={`px-2.5 py-1 rounded-full text-xs font-bold flex items-center gap-1 w-fit
                        ${c.status === 'ACTIVE' || c.status === 'RUNNING' ? 'bg-emerald-50 text-emerald-600 border border-emerald-200' : 'bg-slate-50 text-slate-600 border border-slate-200'}`}>
                        {(c.status === 'ACTIVE' || c.status === 'RUNNING') && <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>}
                        {c.status}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="py-8 text-center text-slate-500 text-sm">No active campaigns found.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Campaign Modal Trigger */}
      <CampaignModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSubmit={handleCreateSubmit}
        isSubmitting={isCreating}
      />
    </div>
  );
};
