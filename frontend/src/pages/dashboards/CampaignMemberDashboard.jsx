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

export const CampaignMemberDashboard = () => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { summary, channels, languages, isLoading } = useAnalytics();
  const { 
    campaigns, 
    createCampaign, 
    isCreating, 
    submitForReview, 
    isSubmittingForReview,
    sendCampaign,
    isSending
  } = useCampaigns();

  const { user } = useAuth();

  const handleCreateSubmit = async (data) => {
    try {
      await createCampaign(data);
      setIsModalOpen(false);
      alert('Campaign draft created successfully! You can now submit it for review.');
    } catch (err) {
      console.error('Campaign creation failed:', err);
      alert('Campaign creation failed. Check console for details.');
    }
  };

  const handleSubmitForReview = async (id) => {
    try {
      await submitForReview({ id, notes: 'Please review this campaign draft.' });
      alert('Campaign submitted for review to the Manager.');
    } catch (err) {
      console.error('Submit for review failed:', err);
      alert('Failed to submit for review.');
    }
  };

  const handleSendCampaign = async (id) => {
    try {
      await sendCampaign(id);
      alert('Campaign dispatch initiated!');
    } catch (err) {
      console.error('Campaign send failed:', err);
      alert('Failed to send campaign.');
    }
  };

  return (
    <div className="space-y-8">
      {/* Top Banner Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-3xl border border-slate-200 shadow-sm relative overflow-hidden">
        <div className="relative z-10">
          <div className="flex items-center gap-2 text-slate-900 font-bold text-xs uppercase tracking-widest mb-1">
            <Zap className="w-4 h-4" />
            <span>Campaign Member Team Dashboard</span>
          </div>
          <h1 className="text-2xl lg:text-3xl font-extrabold text-slate-900 tracking-tight">
            Campaign Member Operations Dashboard
          </h1>
        </div>
        <div className="flex items-center gap-3 relative z-10">
          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-5 py-3 rounded-2xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-100 transition-all duration-300 transform hover:-translate-y-0.5"
          >
            <Plus className="w-4 h-4" />
            <span>Create Campaign</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        <StatCard
          title="Assigned Campaigns"
          value={summary?.total_campaigns || 0}
          change="Awaiting Processing"
          isPositive={true}
          icon={Radio}
          color="blue"
        />
        <StatCard
          title="Pending Communication Tasks"
          value={Math.floor((summary?.active_broadcasts || 0) * 1.5)}
          change="Translations & Approvals"
          isPositive={false}
          icon={Activity}
          color="purple"
        />
        <StatCard
          title="Messages Dispatched"
          value={summary?.total_reach ? summary.total_reach.toLocaleString() : '0'}
          change="Delivered successfully"
          isPositive={true}
          icon={CheckCircle2}
          color="emerald"
        />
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
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {campaigns && campaigns.map((c, i) => (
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
                    <span className={`px-2.5 py-1 rounded-full text-xs font-bold border flex items-center gap-1 w-fit ${
                      c.status === 'APPROVED' ? 'bg-emerald-50 text-emerald-600 border-emerald-200' :
                      c.status === 'REJECTED' ? 'bg-red-50 text-red-600 border-red-200' :
                      c.status === 'SUBMITTED_FOR_REVIEW' ? 'bg-amber-50 text-amber-600 border-amber-200' :
                      c.status === 'RUNNING' ? 'bg-blue-50 text-blue-600 border-blue-200' :
                      'bg-slate-50 text-slate-600 border-slate-200'
                    }`}>
                      {c.status === 'RUNNING' && <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse"></span>}
                      {c.status}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    {c.status === 'DRAFT' && (
                      <button 
                        onClick={() => handleSubmitForReview(c.id)}
                        disabled={isSubmittingForReview}
                        className="px-3 py-1.5 bg-blue-50 text-blue-700 hover:bg-blue-100 rounded-lg text-xs font-bold transition-colors"
                      >
                        Submit for Review
                      </button>
                    )}
                    {c.status === 'APPROVED' && (
                      <button 
                        onClick={() => handleSendCampaign(c.id)}
                        disabled={isSending}
                        className="px-3 py-1.5 bg-emerald-500 text-white hover:bg-emerald-600 rounded-lg text-xs font-bold transition-colors shadow-sm shadow-emerald-100"
                      >
                        Send Notifications
                      </button>
                    )}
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
