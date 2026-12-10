import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { deliveryService } from '../services/deliveryService';
import {
  Activity,
  CheckCircle,
  XCircle,
  Clock,
  RotateCw,
  RefreshCw,
  Filter,
  Search,
  MessageSquare,
  Eye,
  MousePointerClick
} from 'lucide-react';

export const DeliveryTracking = () => {
  const [searchParams] = useSearchParams();
  const initialCampaignId = searchParams.get('campaignId') || '';
  
  const [campaignId, setCampaignId] = useState(initialCampaignId);
  const [channelFilter, setChannelFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');
  
  const [summary, setSummary] = useState({ total: 0, delivered: 0, failed: 0, pending: 0, retrying: 0 });
  const [engagement, setEngagement] = useState({ open_rate: 0, click_through_rate: 0, response_rate: 0, participation_rate: 0, total_opened: 0, total_clicks: 0, total_responses: 0, total_participation: 0, unique_opened: 0, unique_clickers: 0, unique_respondents: 0, unique_participants: 0, total_interested: 0, unique_interested: 0, total_not_interested: 0, unique_not_interested: 0, no_response: 0 });
  const [responses, setResponses] = useState([]);
  const [participations, setParticipations] = useState([]);
  const [deliveries, setDeliveries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const fetchDeliveryData = async () => {
    setLoading(true);
    setError(null);
    try {
      const summaryParams = {};
      if (campaignId) summaryParams.campaign_id = campaignId;
      
      const summaryData = await deliveryService.getDeliveriesSummary(summaryParams);
      setSummary(summaryData);
      
      try {
        const engagementData = await deliveryService.getEngagementSummary(summaryParams);
        setEngagement(engagementData);
      } catch (e) {
        console.error('Failed to fetch engagement data:', e);
      }
      
      if (campaignId) {
        try {
          const respData = await deliveryService.getCampaignResponses(campaignId, { page: 1, size: 50 });
          setResponses(respData || []);
        } catch (e) {
          console.error('Failed to fetch responses:', e);
        }
        
        try {
          const partData = await deliveryService.getCampaignParticipation(campaignId, { page: 1, size: 50 });
          setParticipations(partData || []);
        } catch (e) {
          console.error('Failed to fetch participations:', e);
        }
      } else {
          setResponses([]);
          setParticipations([]);
      }
      
      const listParams = { page: 1, size: 50 };
      if (campaignId) listParams.campaign_id = campaignId;
      if (channelFilter !== 'ALL') listParams.channel = channelFilter;
      if (statusFilter !== 'ALL') listParams.status = statusFilter;
      
      const listData = await deliveryService.getDeliveries(listParams);
      setDeliveries(listData.items || []);
    } catch (err) {
      console.error('Failed to fetch delivery data:', err);
      setError('Unable to load delivery records. Please try again later.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDeliveryData();
    
    // Auto refresh every 15 seconds
    const interval = setInterval(() => {
      fetchDeliveryData();
    }, 15000);
    
    return () => clearInterval(interval);
  }, [campaignId, channelFilter, statusFilter]);

  const StatusIcon = ({ status }) => {
    switch (status) {
      case 'SENT':
      case 'DELIVERED':
        return <CheckCircle className="w-4 h-4 text-emerald-500" />;
      case 'FAILED':
        return <XCircle className="w-4 h-4 text-rose-500" />;
      case 'PENDING':
        return <Clock className="w-4 h-4 text-slate-500" />;
      case 'RETRYING':
        return <RotateCw className="w-4 h-4 text-amber-500 animate-spin-slow" />;
      default:
        return <Activity className="w-4 h-4 text-blue-500" />;
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'SENT':
      case 'DELIVERED':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'FAILED':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'PENDING':
        return 'bg-slate-100 text-slate-700 border-slate-300';
      case 'RETRYING':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      default:
        return 'bg-blue-50 text-blue-700 border-blue-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Activity className="w-6 h-6 text-blue-600" />
            <span>Delivery Tracking</span>
          </h1>
          <p className="text-sm text-slate-500">Monitor real-time status of outgoing campaign messages.</p>
        </div>
        <button
          onClick={fetchDeliveryData}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 font-bold text-sm shadow-sm"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-700 text-sm font-medium">
          {error}
        </div>
      )}

      {/* Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Total Messages</p>
          <h2 className="text-2xl font-black text-slate-900">{summary.total.toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-emerald-100 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-emerald-600 uppercase tracking-wider mb-1 flex items-center gap-1"><CheckCircle className="w-3 h-3"/> Delivered</p>
          <h2 className="text-2xl font-black text-emerald-700">{summary.delivered.toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-rose-100 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-rose-600 uppercase tracking-wider mb-1 flex items-center gap-1"><XCircle className="w-3 h-3"/> Failed</p>
          <h2 className="text-2xl font-black text-rose-700">{summary.failed.toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><Clock className="w-3 h-3"/> Pending</p>
          <h2 className="text-2xl font-black text-slate-700">{summary.pending.toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-amber-100 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-amber-600 uppercase tracking-wider mb-1 flex items-center gap-1"><RotateCw className="w-3 h-3"/> Retrying</p>
          <h2 className="text-2xl font-black text-amber-700">{summary.retrying.toLocaleString()}</h2>
        </div>
      </div>

      {/* Engagement Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-2xl border border-indigo-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-indigo-50 to-white">
          <p className="text-xs font-semibold text-indigo-600 uppercase tracking-wider mb-1 flex items-center gap-1"><Eye className="w-3 h-3"/> Open Rate</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-indigo-700">{engagement.open_rate}%</h2>
            <span className="text-xs text-indigo-500 font-medium mb-1">({(engagement.unique_opened || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-violet-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-violet-50 to-white">
          <p className="text-xs font-semibold text-violet-600 uppercase tracking-wider mb-1 flex items-center gap-1"><MousePointerClick className="w-3 h-3"/> Click-Through Rate</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-violet-700">{engagement.click_through_rate}%</h2>
            <span className="text-xs text-violet-500 font-medium mb-1">({(engagement.unique_clickers || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-blue-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-blue-50 to-white">
          <p className="text-xs font-semibold text-blue-600 uppercase tracking-wider mb-1 flex items-center gap-1"><MessageSquare className="w-3 h-3"/> Response Rate</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-blue-700">{engagement.response_rate || 0}%</h2>
            <span className="text-xs text-blue-500 font-medium mb-1">({(engagement.unique_respondents || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-emerald-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-emerald-50 to-white">
          <p className="text-xs font-semibold text-emerald-600 uppercase tracking-wider mb-1 flex items-center gap-1"><Activity className="w-3 h-3"/> Participation Rate</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-emerald-700">{engagement.participation_rate || 0}%</h2>
            <span className="text-xs text-emerald-500 font-medium mb-1">({(engagement.unique_participants || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><Eye className="w-3 h-3"/> Total Opens</p>
          <h2 className="text-2xl font-black text-slate-800">{(engagement.total_opened || 0).toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><MousePointerClick className="w-3 h-3"/> Total Clicks</p>
          <h2 className="text-2xl font-black text-slate-800">{(engagement.total_clicks || 0).toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><MessageSquare className="w-3 h-3"/> Total Responses</p>
          <h2 className="text-2xl font-black text-slate-800">{(engagement.total_responses || 0).toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><Activity className="w-3 h-3"/> Total Participations</p>
          <h2 className="text-2xl font-black text-slate-800">{(engagement.total_participation || 0).toLocaleString()}</h2>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-emerald-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-emerald-50 to-white">
          <p className="text-xs font-semibold text-emerald-600 uppercase tracking-wider mb-1 flex items-center gap-1"><CheckCircle className="w-3 h-3"/> Interested</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-emerald-700">{(engagement.total_interested || 0).toLocaleString()}</h2>
            <span className="text-xs text-emerald-500 font-medium mb-1">({(engagement.unique_interested || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-rose-100 shadow-sm flex flex-col justify-center bg-gradient-to-br from-rose-50 to-white">
          <p className="text-xs font-semibold text-rose-600 uppercase tracking-wider mb-1 flex items-center gap-1"><XCircle className="w-3 h-3"/> Not Interested</p>
          <div className="flex items-end gap-2">
            <h2 className="text-3xl font-black text-rose-700">{(engagement.total_not_interested || 0).toLocaleString()}</h2>
            <span className="text-xs text-rose-500 font-medium mb-1">({(engagement.unique_not_interested || 0).toLocaleString()} unique)</span>
          </div>
        </div>
        <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-center">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1 flex items-center gap-1"><Clock className="w-3 h-3"/> No Response</p>
          <h2 className="text-2xl font-black text-slate-800">{(engagement.no_response || 0).toLocaleString()}</h2>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-col md:flex-row items-center justify-between gap-4 bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-2 border-r border-slate-200 pr-4 mr-2">
            <Filter className="w-4 h-4 text-slate-400" />
            <span className="text-xs font-semibold text-slate-500">STATUS:</span>
            {['ALL', 'DELIVERED', 'FAILED', 'PENDING', 'RETRYING'].map(s => (
              <button
                key={s}
                onClick={() => setStatusFilter(s)}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                  statusFilter === s ? 'bg-slate-800 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {s}
              </button>
            ))}
          </div>
          
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-slate-500">CHANNEL:</span>
            {['ALL', 'EMAIL', 'SMS', 'WHATSAPP', 'PUSH', 'WEB'].map(c => (
              <button
                key={c}
                onClick={() => setChannelFilter(c)}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                  channelFilter === c ? 'bg-blue-100 text-blue-700' : 'bg-white text-slate-500 hover:bg-slate-50 border border-slate-200'
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-500 uppercase tracking-wider">
                <th className="p-4">Recipient</th>
                <th className="p-4">Channel</th>
                <th className="p-4">Status</th>
                <th className="p-4">Retry Count</th>
                <th className="p-4">Last Updated</th>
                <th className="p-4">Reason</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {deliveries.length === 0 && !loading && (
                <tr>
                  <td colSpan="6" className="p-8 text-center text-slate-500 font-medium">
                    No delivery records found.
                  </td>
                </tr>
              )}
              {deliveries.map(d => (
                <tr key={d.id} className="hover:bg-slate-50 transition-colors">
                  <td className="p-4 text-sm font-semibold text-slate-700">
                    {d.recipient}
                  </td>
                  <td className="p-4">
                    <span className="px-2 py-1 bg-slate-100 text-slate-700 text-xs font-bold rounded-lg border border-slate-200">
                      {d.channel}
                    </span>
                  </td>
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <StatusIcon status={d.status} />
                      <span className={`px-2.5 py-1 text-xs font-bold rounded-full border ${getStatusBadge(d.status)}`}>
                        {d.status}
                      </span>
                    </div>
                  </td>
                  <td className="p-4 text-sm text-slate-600 font-medium">
                    {d.retry_count}
                  </td>
                  <td className="p-4 text-xs text-slate-500 font-medium">
                    {new Date(d.updated_at).toLocaleString()}
                  </td>
                  <td className="p-4 text-xs text-slate-500">
                    {d.error_message || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Responses Table */}
      {campaignId && (
        <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden mt-6">
          <div className="p-4 border-b border-slate-200 bg-slate-50">
            <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2"><MessageSquare className="w-5 h-5 text-blue-600" /> Responses / Feedback</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-500 uppercase tracking-wider">
                  <th className="p-4">Channel</th>
                  <th className="p-4">Recipient</th>
                  <th className="p-4">Response</th>
                  <th className="p-4">Date/Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {responses.length === 0 ? (
                  <tr>
                    <td colSpan="4" className="p-8 text-center text-slate-500 font-medium">
                      No responses found.
                    </td>
                  </tr>
                ) : (
                  responses.map((r, i) => (
                    <tr key={i} className="hover:bg-slate-50 transition-colors">
                      <td className="p-4"><span className="px-2 py-1 bg-slate-100 text-slate-700 text-xs font-bold rounded-lg border border-slate-200">{r.channel}</span></td>
                      <td className="p-4 text-sm font-semibold text-slate-700">{r.recipient || '-'}</td>
                      <td className="p-4 text-sm text-slate-600">{r.response_content || '-'}</td>
                      <td className="p-4 text-xs text-slate-500 font-medium">{new Date(r.created_at).toLocaleString()}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Participations Table */}
      {campaignId && participations.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden mt-6">
          <div className="p-4 border-b border-slate-200 bg-slate-50">
            <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2"><Activity className="w-5 h-5 text-emerald-600" /> Participation Actions</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-500 uppercase tracking-wider">
                  <th className="p-4">Channel</th>
                  <th className="p-4">Type</th>
                  <th className="p-4">Recipient</th>
                  <th className="p-4">Date/Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {participations.map((p, i) => (
                  <tr key={i} className="hover:bg-slate-50 transition-colors">
                    <td className="p-4"><span className="px-2 py-1 bg-slate-100 text-slate-700 text-xs font-bold rounded-lg border border-slate-200">{p.channel}</span></td>
                    <td className="p-4 text-sm font-semibold text-slate-700">{p.participation_type || '-'}</td>
                    <td className="p-4 text-sm text-slate-600">{p.recipient || '-'}</td>
                    <td className="p-4 text-xs text-slate-500 font-medium">{new Date(p.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

    </div>
  );
};
