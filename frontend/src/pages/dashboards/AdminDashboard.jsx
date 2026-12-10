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
import { StatCard } from '../../components/StatCard';
import { CampaignModal } from '../../components/CampaignModal';
import { useAnalytics } from '../../hooks/useAnalytics';
import { useCampaigns } from '../../hooks/useCampaigns';
import { useAuth } from '../../hooks/useAuth';
import { campaignService } from '../../services/campaignService';

export const AdminDashboard = () => {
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
            Platform Administration Dashboard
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
        {/* Channel Dissemination Percentages */}
        <div className="lg:col-span-2 bg-white border border-slate-200 shadow-sm rounded-3xl p-6">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="font-bold text-slate-900 text-base">Channel Distribution & Delivery</h3>
              <p className="text-xs text-slate-500">Percentage of messages dispatched via each channel</p>
            </div>
          </div>
          <div className="w-full space-y-6 mt-4">
            {(!channels || channels.length === 0) ? (
              <div className="flex items-center justify-center h-48 text-slate-400 text-sm font-medium border-2 border-dashed border-slate-100 rounded-xl">
                No active delivery data available yet.
              </div>
            ) : (
              channels.map((ch, idx) => {
                const totalDispatchedAllChannels = channels.reduce((acc, curr) => acc + (curr.messages_dispatched || 0), 0);
                const distributionPercentage = totalDispatchedAllChannels > 0
                  ? ((ch.messages_dispatched / totalDispatchedAllChannels) * 100).toFixed(1)
                  : 0;

                const colors = [
                  'bg-blue-500', 'bg-emerald-500', 'bg-indigo-500', 'bg-amber-500', 'bg-rose-500'
                ];
                const bgClass = colors[idx % colors.length];

                return (
                  <div key={ch.channel_name} className="space-y-2">
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-bold text-slate-800">{ch.channel_name}</span>
                      <div className="flex items-center gap-4 text-xs font-semibold">
                        <span className="text-slate-500">{ch.messages_dispatched.toLocaleString()} msgs</span>
                        <span className="text-slate-900 bg-slate-100 px-2 py-0.5 rounded-full">{distributionPercentage}% of total</span>
                      </div>
                    </div>
                    <div className="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
                      <div 
                        className={`h-full ${bgClass} rounded-full transition-all duration-1000`} 
                        style={{ width: `${distributionPercentage}%` }}
                      ></div>
                    </div>
                    <div className="flex justify-between text-[10px] text-slate-400 font-medium">
                      <span>Delivery Success: {ch.delivery_rate}%</span>
                      <span>Failed: {ch.failed_deliveries}</span>
                    </div>
                  </div>
                );
              })
            )}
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
                    data={languagePieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {languagePieData.map((entry, index) => (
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
          <div className="space-y-2 text-xs pt-2 border-t border-slate-200 overflow-y-auto max-h-32 pr-1 custom-scrollbar">
            {(!languagePieData || languagePieData.length === 0) ? (
              <div className="text-center text-slate-400 py-4">No language data available.</div>
            ) : (
              languagePieData.map(item => (
                <div key={item.name} className="flex items-center justify-between text-slate-700">
                  <span className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: item.color }}></span>
                    <span className="truncate max-w-[120px]">{item.name}</span>
                  </span>
                  <span className="font-bold text-slate-900">{item.value.toLocaleString()}</span>
                </div>
              ))
            )}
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
              {campaigns && campaigns.slice(0, 5).map((c, i) => (
                <tr key={i} className="hover:bg-slate-50/50 transition-colors">
                  <td className="py-3.5 px-4 font-semibold text-slate-900">{c.name || c.title}</td>
                  <td className="py-3.5 px-4 text-xs">{c.category}</td>
                  <td className="py-3.5 px-4">
                    <div className="flex gap-1">
                      {c.target_languages?.map(l => (
                        <span key={l} className="px-2 py-0.5 bg-slate-200 text-blue-700 rounded text-[10px] font-bold uppercase">{l}</span>
                      ))}
                    </div>
                  </td>
                  <td className="py-3.5 px-4 text-xs text-slate-500">{c.target_channels?.join(', ')}</td>
                  <td className="py-3.5 px-4 font-bold text-slate-800">{c.total_audience_count?.toLocaleString()}</td>
                  <td className="py-3.5 px-4">
                    <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-600 border border-emerald-200 flex items-center gap-1 w-fit">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
                      {c.status}
                    </span>
                  </td>
                </tr>
              ))}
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
