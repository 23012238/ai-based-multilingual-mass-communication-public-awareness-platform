import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { 
  MessageSquare, ThumbsUp, Minus, ThumbsDown, 
  Download, Filter, Search, BarChart2 
} from 'lucide-react';
import { 
  LineChart, Line, PieChart, Pie, Cell, 
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer 
} from 'recharts';
import { feedbackService } from '../services/feedbackService';

const COLORS = ['#10b981', '#64748b', '#ef4444'];

export const FeedbackDashboard = () => {
  const [days, setDays] = useState(30);
  const [filterSentiment, setFilterSentiment] = useState('');
  const [filterChannel, setFilterChannel] = useState('');

  // Queries
  const { data: overview, isLoading: loadingOverview } = useQuery({
    queryKey: ['feedbackOverview'],
    queryFn: feedbackService.getOverview,
  });

  const { data: trend, isLoading: loadingTrend } = useQuery({
    queryKey: ['feedbackTrend', days],
    queryFn: () => feedbackService.getTrend(days),
  });

  const { data: feedbackData, isLoading: loadingFeedback } = useQuery({
    queryKey: ['feedbackList', filterSentiment, filterChannel],
    queryFn: () => feedbackService.getFeedbackList({ 
      sentiment: filterSentiment || undefined,
      channel: filterChannel || undefined,
      page: 1,
      size: 50
    }),
  });

  const handleExport = async () => {
    try {
      const blob = await feedbackService.exportFeedback({
        sentiment: filterSentiment || undefined,
        channel: filterChannel || undefined,
      });
      const url = window.URL.createObjectURL(new Blob([blob]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'feedback_export.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      console.error('Failed to export CSV', error);
    }
  };

  const pieData = overview ? [
    { name: 'Positive', value: overview.positive_count },
    { name: 'Neutral', value: overview.neutral_count },
    { name: 'Negative', value: overview.negative_count },
  ] : [];

  return (
    <div className="p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Feedback & Sentiment Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Monitor audience sentiment and feedback across all campaigns.</p>
        </div>
        <button 
          onClick={handleExport}
          className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors"
        >
          <Download className="w-4 h-4" />
          Export CSV
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <StatCard 
          title="Total Feedback" 
          value={overview?.total_feedback || 0} 
          icon={MessageSquare} 
          color="text-blue-600" 
          bg="bg-blue-50" 
        />
        <StatCard 
          title="Positive" 
          value={overview?.positive_count || 0}
          subtitle={`${overview?.positive_percentage?.toFixed(1) || 0}%`} 
          icon={ThumbsUp} 
          color="text-emerald-600" 
          bg="bg-emerald-50" 
        />
        <StatCard 
          title="Neutral" 
          value={overview?.neutral_count || 0} 
          subtitle={`${overview?.neutral_percentage?.toFixed(1) || 0}%`}
          icon={Minus} 
          color="text-slate-600" 
          bg="bg-slate-50" 
        />
        <StatCard 
          title="Negative" 
          value={overview?.negative_count || 0} 
          subtitle={`${overview?.negative_percentage?.toFixed(1) || 0}%`}
          icon={ThumbsDown} 
          color="text-red-600" 
          bg="bg-red-50" 
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sentiment Overview Pie */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-800 mb-6">Sentiment Breakdown</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '12px', color: '#0f172a' }} itemStyle={{ color: '#0f172a' }} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Sentiment Trend Line */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm lg:col-span-2">
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-sm font-semibold text-slate-800">Engagement & Sentiment Trend</h3>
            <select 
              value={days}
              onChange={(e) => setDays(Number(e.target.value))}
              className="text-sm border-slate-200 rounded-lg"
            >
              <option value={7}>Last 7 Days</option>
              <option value={30}>Last 30 Days</option>
              <option value={90}>Last 90 Days</option>
            </select>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trend || []}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="date" tick={{fontSize: 12}} stroke="#94a3b8" />
                <YAxis tick={{fontSize: 12}} stroke="#94a3b8" />
                <Tooltip contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '12px', color: '#0f172a' }} itemStyle={{ color: '#0f172a' }} />
                <Legend />
                <Line type="monotone" dataKey="positive" stroke="#10b981" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="neutral" stroke="#64748b" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="negative" stroke="#ef4444" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Feedback Data Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-4 border-b border-slate-200 flex flex-wrap gap-4 items-center justify-between bg-slate-50">
          <h3 className="font-semibold text-slate-800 flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-500" />
            Detailed Feedback
          </h3>
          <div className="flex items-center gap-3">
            <select 
              value={filterSentiment} 
              onChange={(e) => setFilterSentiment(e.target.value)}
              className="text-sm border-slate-200 rounded-lg"
            >
              <option value="">All Sentiments</option>
              <option value="Positive">Positive</option>
              <option value="Neutral">Neutral</option>
              <option value="Negative">Negative</option>
            </select>
            <select 
              value={filterChannel} 
              onChange={(e) => setFilterChannel(e.target.value)}
              className="text-sm border-slate-200 rounded-lg"
            >
              <option value="">All Channels</option>
              <option value="EMAIL">Email</option>
              <option value="SMS">SMS</option>
              <option value="WHATSAPP">WhatsApp</option>
            </select>
          </div>
        </div>
        
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-white border-b border-slate-200 text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="p-4">Date</th>
                <th className="p-4">Channel</th>
                <th className="p-4">Feedback</th>
                <th className="p-4">Sentiment</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loadingFeedback ? (
                <tr>
                  <td colSpan="4" className="p-8 text-center text-slate-500 text-sm">Loading feedback...</td>
                </tr>
              ) : feedbackData?.items?.length === 0 ? (
                <tr>
                  <td colSpan="4" className="p-8 text-center text-slate-500 text-sm">No feedback found.</td>
                </tr>
              ) : (
                feedbackData?.items?.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50 transition-colors">
                    <td className="p-4 text-sm text-slate-600 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleDateString()}
                    </td>
                    <td className="p-4 text-sm font-medium text-slate-700">
                      {item.channel}
                    </td>
                    <td className="p-4 text-sm text-slate-700 max-w-lg truncate">
                      {item.feedback_text}
                    </td>
                    <td className="p-4">
                      <span className={`inline-flex items-center px-2 py-1 rounded-md text-xs font-medium ${
                        item.sentiment === 'Positive' ? 'bg-emerald-100 text-emerald-700' :
                        item.sentiment === 'Negative' ? 'bg-red-100 text-red-700' :
                        'bg-slate-100 text-slate-700'
                      }`}>
                        {item.sentiment}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

// Helper Component for Stat Cards
const StatCard = ({ title, value, subtitle, icon: Icon, color, bg }) => (
  <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex items-center gap-4">
    <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${bg}`}>
      <Icon className={`w-6 h-6 ${color}`} />
    </div>
    <div>
      <p className="text-sm font-medium text-slate-500 mb-1">{title}</p>
      <div className="flex items-end gap-2">
        <h3 className="text-2xl font-bold text-slate-900">{value.toLocaleString()}</h3>
        {subtitle && <span className="text-sm font-medium text-slate-400 mb-1">{subtitle}</span>}
      </div>
    </div>
  </div>
);
