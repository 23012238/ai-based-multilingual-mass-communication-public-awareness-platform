import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Megaphone,
  Plus,
  Search,
  Globe,
  Radio,
  Copy,
  CheckCircle2,
  XCircle,
  Pause,
  Play,
  History,
  FileCheck,
  Ban,
  Clock,
  Edit
} from 'lucide-react';
import { CampaignModal } from '../components/CampaignModal';
import { SendChannelModal } from '../components/SendChannelModal';
import { ScheduleModal } from '../components/ScheduleModal';
import { campaignService } from '../services/campaignService';
import { useAuth } from '../hooks/useAuth';
import { useCampaigns } from '../hooks/useCampaigns';

export const Campaigns = () => {
  const { user } = useAuth();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [sendModalOpen, setSendModalOpen] = useState(false);
  const [scheduleModalOpen, setScheduleModalOpen] = useState(false);
  const [selectedCampaignForSend, setSelectedCampaignForSend] = useState(null);
  const [selectedLanguageForSend, setSelectedLanguageForSend] = useState(null);
  const [selectedCampaignForSchedule, setSelectedCampaignForSchedule] = useState(null);
  const [selectedFilter, setSelectedFilter] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');
  const navigate = useNavigate();

  // Audit Logs Drawer
  const [auditDrawerOpen, setAuditDrawerOpen] = useState(false);
  const [auditLogs, setAuditLogs] = useState([]);
  const [activeCampaignTitle, setActiveCampaignTitle] = useState('');
  const [campaignToEdit, setCampaignToEdit] = useState(null);
  
  // Review Modal State
  const [reviewModalOpen, setReviewModalOpen] = useState(false);
  const [reviewAction, setReviewAction] = useState('approve');
  const [reviewComments, setReviewComments] = useState('');
  const [selectedCampaignForReview, setSelectedCampaignForReview] = useState(null);
  
  const { campaigns, refetch, isCreating, isUpdating, createCampaign, updateCampaign } = useCampaigns();

  const handleSaveCampaign = async (formData) => {
    try {
      if (campaignToEdit) {
        await updateCampaign({ id: campaignToEdit.id, data: formData });
      } else {
        await createCampaign(formData);
      }
      setIsModalOpen(false);
      setCampaignToEdit(null);
    } catch (err) {
      console.error('Failed to save campaign:', err);
    }
  };

  const displayCampaigns = (campaigns || []).filter(item => {
    if (selectedFilter !== 'ALL' && item.status !== selectedFilter) return false;
    if (searchTerm && !item.title.toLowerCase().includes(searchTerm.toLowerCase())) return false;
    return true;
  });

  const handleClone = async (id, title) => {
    try {
      await campaignService.cloneCampaign(id, `Copy of ${title}`);
      if (refetch) refetch();
    } catch (err) {
      console.error('Clone failed:', err);
    }
  };

  const handleStateTransition = async (id, action) => {
    try {
      if (action === 'submit') await campaignService.submitForReview(id, 'Submitted for review via web dashboard.');
      else if (action === 'pause') await campaignService.pauseCampaign(id, 'Paused by operator.');
      else if (action === 'resume') await campaignService.resumeCampaign(id, 'Resumed broadcast delivery.');
      else if (action === 'cancel') await campaignService.cancelCampaign(id, 'Cancelled by operator.');
      else if (action === 'cancel-schedule') await campaignService.cancelSchedule(id);
      if (refetch) refetch();
    } catch (err) {
      console.error(`Transition ${action} failed:`, err);
    }
  };

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    if (!reviewComments) return;
    try {
      if (reviewAction === 'approve') {
        await campaignService.approveCampaign(selectedCampaignForReview.id, reviewComments);
      } else {
        await campaignService.rejectCampaign(selectedCampaignForReview.id, reviewComments);
      }
      setReviewModalOpen(false);
      setReviewComments('');
      if (refetch) refetch();
    } catch (err) {
      console.error('Review failed:', err);
    }
  };

  const handleViewAuditLogs = async (id, title) => {
    setActiveCampaignTitle(title);
    setAuditDrawerOpen(true);
    try {
      const logs = await campaignService.getAuditLogs(id);
      setAuditLogs(logs || []);
    } catch (err) {
      console.error('Failed to load audit logs:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Megaphone className="w-6 h-6 text-blue-600" />
            <span>Mass Campaign Management & Lifecycle</span>
          </h1>
          <p className="text-sm text-slate-500">Configure, review, clone, and monitor public awareness broadcasts across Indic languages.</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-100"
        >
          <Plus className="w-4 h-4" />
          <span>New Campaign</span>
        </button>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col md:flex-row items-center justify-between gap-4 bg-white p-4 rounded-2xl border border-slate-200">
        <div className="flex items-center gap-2 overflow-x-auto w-full md:w-auto">
          {['ALL', 'DRAFT', 'SUBMITTED_FOR_REVIEW', 'APPROVED', 'READY_TO_SEND', 'SCHEDULED', 'RUNNING', 'ACTIVE', 'PAUSED', 'COMPLETED', 'CANCELLED'].map(status => (
            <button
              key={status}
              onClick={() => setSelectedFilter(status)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all whitespace-nowrap ${
                selectedFilter === status
                  ? 'bg-blue-700 text-white shadow-md'
                  : 'bg-white text-slate-500 hover:bg-slate-200'
              }`}
            >
              {status.replace(/_/g, ' ')}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 w-full md:w-72 bg-white px-3 py-2 rounded-xl border border-slate-200">
          <Search className="w-4 h-4 text-slate-500" />
          <input
            type="text"
            placeholder="Search campaigns..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-transparent border-none outline-none text-xs text-slate-800 placeholder-slate-500 w-full"
          />
        </div>
      </div>

      {/* Campaign Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {displayCampaigns.map(item => (
          <div key={item.id} className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-6 rounded-3xl border border-slate-200 hover:border-blue-200 transition-all duration-300 flex flex-col justify-between space-y-4">
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                  item.priority === 'EMERGENCY' ? 'bg-rose-950 text-red-600 border border-rose-800' : 'bg-slate-200 text-blue-700'
                }`}>
                  {item.priority} PRIORITY
                </span>
                <span className={`px-2.5 py-1 rounded-full text-xs font-bold border ${
                  item.status === 'RUNNING' || item.status === 'ACTIVE' || item.status === 'COMPLETED' || (item.status === 'SCHEDULED' && item.scheduled_at && new Date(item.scheduled_at.endsWith('Z') ? item.scheduled_at : item.scheduled_at + 'Z') <= new Date()) ? 'bg-emerald-50 text-emerald-600 border-emerald-800' :
                  item.status === 'DRAFT' ? 'bg-slate-200 text-slate-700 border-slate-300' :
                  item.status === 'PAUSED' ? 'bg-amber-50 text-amber-600 border-amber-200' : 'bg-cyan-950 text-blue-700 border-cyan-800'
                }`}>
                  {item.status}
                </span>
              </div>

              <h3 className="font-bold text-lg text-slate-900 mb-1">{item.title || item.name}</h3>
              <p className="text-xs text-slate-500 mb-3">
                {item.category} • Created on {typeof item.created_at === 'string' ? item.created_at.split('T')[0] : '2026-07-25'}
                {item.scheduled_at && ` • Scheduled for ${new Date(item.scheduled_at.endsWith('Z') ? item.scheduled_at : item.scheduled_at + 'Z').toLocaleString()}`}
              </p>

              <div className="space-y-2 text-xs">
                <div className="flex items-center gap-2 text-slate-700">
                  <Globe className="w-4 h-4 text-blue-600" />
                  <span>Target Languages:</span>
                  <div className="flex gap-1">
                    {(item.target_languages || []).map(l => (
                      <button
                        key={l}
                        onClick={() => {
                          setSelectedCampaignForSend(item);
                          setSelectedLanguageForSend(l);
                          setSendModalOpen(true);
                        }}
                        className="px-2 py-0.5 bg-white text-blue-700 rounded font-bold uppercase text-[10px] border border-slate-200 hover:bg-blue-50 hover:border-blue-300 transition-colors cursor-pointer"
                        title={`Send in ${l.toUpperCase()}`}
                      >
                        {l}
                      </button>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-2 text-slate-700">
                  <Radio className="w-4 h-4 text-blue-400" />
                  <span>Target Reach:</span>
                  <span className="font-bold text-slate-900">{(item.total_audience_count || 0).toLocaleString()} Citizens</span>
                </div>
              </div>
            </div>

            {/* Lifecycle Action Bar */}
            <div className="pt-3 border-t border-slate-200 flex items-center justify-between text-xs">
              <div className="flex items-center gap-1.5">
                <button
                  onClick={() => handleViewAuditLogs(item.id, item.title || item.name)}
                  className="text-slate-500 hover:text-blue-600 flex items-center gap-1.5 font-medium"
                >
                  <History className="w-3.5 h-3.5" />
                  <span>Audit Logs</span>
                </button>
                {['SCHEDULED', 'RUNNING', 'ACTIVE', 'COMPLETED'].includes(item.status) && (
                  <button
                    onClick={() => navigate(`/delivery-tracking?campaignId=${item.id}`)}
                    className="ml-2 text-blue-600 hover:text-blue-700 flex items-center gap-1.5 font-semibold text-xs bg-blue-50 px-2 py-1 rounded-md"
                  >
                    <FileCheck className="w-3.5 h-3.5" />
                    <span>Track Delivery</span>
                  </button>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  onClick={() => {
                    setCampaignToEdit(item);
                    setIsModalOpen(true);
                  }}
                  className="px-2.5 py-1.5 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold flex items-center gap-1 border border-indigo-200"
                  title="Edit Campaign"
                >
                  <Edit className="w-3.5 h-3.5" />
                  <span>Edit</span>
                </button>

                {(item.status === 'APPROVED' || item.status === 'READY_TO_SEND') && (
                  <>
                    <button 
                      onClick={() => { setSelectedCampaignForSend(item); setSendModalOpen(true); }}
                      className="px-2.5 py-1.5 rounded-lg bg-blue-500 hover:bg-blue-600 text-white font-semibold flex items-center gap-1 shadow-sm"
                    >
                      <Radio className="w-3.5 h-3.5" /> Send via Channel
                    </button>
                    <button 
                      onClick={() => { setSelectedCampaignForSchedule(item); setScheduleModalOpen(true); }}
                      className="px-2.5 py-1.5 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold flex items-center gap-1 border border-indigo-200"
                    >
                      <Clock className="w-3.5 h-3.5" /> Schedule
                    </button>
                  </>
                )}

                {item.status === 'SCHEDULED' && (
                  <button onClick={() => handleStateTransition(item.id, 'cancel-schedule')} className="px-2.5 py-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 font-semibold flex items-center gap-1 border border-rose-200">
                    <XCircle className="w-3.5 h-3.5" /> Unschedule
                  </button>
                )}

                {item.status === 'DRAFT' && (!user || user.role !== 'MANAGER') && (
                  <button onClick={() => handleStateTransition(item.id, 'submit')} className="px-2.5 py-1.5 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-700 font-semibold flex items-center gap-1 border border-indigo-200">
                    <FileCheck className="w-3.5 h-3.5" /> Submit Review
                  </button>
                )}

                {item.status === 'SUBMITTED_FOR_REVIEW' && user && (user.role === 'MANAGER' || user.role === 'ADMIN') && (
                  <>
                    <button onClick={() => { setSelectedCampaignForReview(item); setReviewAction('approve'); setReviewModalOpen(true); }} className="px-2.5 py-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-semibold flex items-center gap-1 border border-emerald-200">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Approve
                    </button>
                    <button onClick={() => { setSelectedCampaignForReview(item); setReviewAction('reject'); setReviewModalOpen(true); }} className="px-2.5 py-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 font-semibold flex items-center gap-1 border border-rose-200">
                      <XCircle className="w-3.5 h-3.5" /> Reject
                    </button>
                  </>
                )}

                {(item.status === 'RUNNING' || item.status === 'ACTIVE') && (
                  <button onClick={() => handleStateTransition(item.id, 'pause')} className="px-2.5 py-1.5 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-700 font-semibold flex items-center gap-1 border border-amber-200">
                    <Pause className="w-3.5 h-3.5" /> Pause
                  </button>
                )}

                {item.status === 'PAUSED' && (
                  <button onClick={() => handleStateTransition(item.id, 'resume')} className="px-2.5 py-1.5 rounded-lg bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-semibold flex items-center gap-1 border border-emerald-200">
                    <Play className="w-3.5 h-3.5" /> Resume
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* AUDIT LOG DRAWER */}
      {auditDrawerOpen && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-end z-50">
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 max-w-md w-full h-full p-6 border-l border-slate-200 space-y-4 overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <h3 className="text-md font-bold text-slate-900 flex items-center gap-2">
                <History className="w-4 h-4 text-blue-600" />
                <span>Lifecycle History Log</span>
              </h3>
              <button onClick={() => setAuditDrawerOpen(false)} className="text-slate-500 hover:text-slate-800">✕</button>
            </div>

            <p className="text-xs text-slate-500 font-semibold">{activeCampaignTitle}</p>

            <div className="space-y-3 text-xs">
              {auditLogs.length === 0 ? (
                <p className="text-slate-500">No transition history recorded for this campaign.</p>
              ) : (
                auditLogs.map((log) => (
                  <div key={log.id} className="p-3 rounded-xl bg-white border border-slate-200 space-y-1">
                    <div className="flex items-center justify-between font-bold text-blue-600">
                      <span>{log.action}</span>
                      <span className="text-slate-500 font-normal text-[10px]">{new Date(log.created_at).toLocaleString()}</span>
                    </div>
                    <div className="text-slate-700">
                      Status: <span className="text-slate-500">{log.from_status || 'NONE'}</span> → <span className="text-emerald-600 font-semibold">{log.to_status}</span>
                    </div>
                    {log.notes && <div className="text-slate-500 italic text-[11px]">{log.notes}</div>}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Campaign Modal */}
      {isModalOpen && (
        <CampaignModal 
          isOpen={isModalOpen} 
          onClose={() => {
            setIsModalOpen(false);
            setCampaignToEdit(null);
          }} 
          onSubmit={handleSaveCampaign} 
          isSubmitting={isCreating || isUpdating} 
          initialData={campaignToEdit} 
        />
      )}
      
      {/* Send Channel Modal */}
      {sendModalOpen && (
        <SendChannelModal
          isOpen={sendModalOpen}
          onClose={() => { setSendModalOpen(false); setSelectedLanguageForSend(null); }}
          campaign={selectedCampaignForSend}
          initialLanguage={selectedLanguageForSend}
        />
      )}

      {/* Schedule Modal */}
      {scheduleModalOpen && (
        <ScheduleModal
          isOpen={scheduleModalOpen}
          onClose={() => setScheduleModalOpen(false)}
          campaign={selectedCampaignForSchedule}
          onSuccess={() => { if (refetch) refetch(); }}
        />
      )}
      {reviewModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl w-full max-w-md overflow-hidden shadow-xl">
            <div className={`p-6 border-b ${reviewAction === 'approve' ? 'border-emerald-100 bg-emerald-50/50' : 'border-rose-100 bg-rose-50/50'}`}>
              <h2 className={`text-xl font-bold ${reviewAction === 'approve' ? 'text-emerald-900' : 'text-rose-900'}`}>
                {reviewAction === 'approve' ? 'Approve Campaign' : 'Reject Campaign'}
              </h2>
              <p className={`text-sm mt-1 ${reviewAction === 'approve' ? 'text-emerald-700' : 'text-rose-700'}`}>
                Please provide {reviewAction === 'approve' ? 'approval comments' : 'a reason for rejection'}
              </p>
            </div>
            <form onSubmit={handleReviewSubmit} className="p-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  Comments / Reason <span className="text-red-500">*</span>
                </label>
                <textarea 
                  required
                  rows="3" 
                  value={reviewComments}
                  onChange={(e) => setReviewComments(e.target.value)}
                  placeholder={reviewAction === 'approve' ? 'Looks good to send.' : 'Please update the target audience.'}
                  className="w-full p-2 border border-slate-300 rounded-lg outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 text-slate-900"
                ></textarea>
              </div>
              <div className="pt-4 flex items-center justify-end gap-3">
                <button 
                  type="button" 
                  onClick={() => setReviewModalOpen(false)} 
                  className="px-4 py-2 text-sm font-medium text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button 
                  type="submit" 
                  className={`px-4 py-2 text-sm font-medium text-white rounded-lg transition-colors shadow-sm ${reviewAction === 'approve' ? 'bg-emerald-600 hover:bg-emerald-700' : 'bg-rose-600 hover:bg-rose-700'}`}
                >
                  Confirm {reviewAction === 'approve' ? 'Approval' : 'Rejection'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
