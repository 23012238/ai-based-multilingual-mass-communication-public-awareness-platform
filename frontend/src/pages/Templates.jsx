import React, { useState, useEffect } from 'react';
import {
  FileText,
  Plus,
  Search,
  Filter,
  Mail,
  MessageSquare,
  PhoneCall,
  Sparkles,
  Edit2,
  Trash2,
  Eye,
  CheckCircle2,
  AlertCircle,
  X,
  Copy
} from 'lucide-react';
import { templateService } from '../services/templateService';

export const Templates = () => {
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedChannel, setSelectedChannel] = useState('All'); // 'All' | 'Email' | 'SMS' | 'WhatsApp' | 'Voice'
  const [categoryFilter, setCategoryFilter] = useState('');
  const [search, setSearch] = useState('');

  // Modals
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingTemplate, setEditingTemplate] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    category: 'Public Awareness',
    channel: 'Email',
    content: 'Hello {{full_name}}, emergency alert in {{city}}.',
    language: 'en',
    is_active: true
  });

  // Preview Modal
  const [isPreviewOpen, setIsPreviewOpen] = useState(false);
  const [previewTemplate, setPreviewTemplate] = useState(null);
  const [previewData, setPreviewData] = useState(null);

  const [notice, setNotice] = useState(null);

  const fetchTemplates = async () => {
    setLoading(true);
    try {
      const data = await templateService.getTemplates({
        channel: selectedChannel === 'All' ? undefined : selectedChannel,
        category: categoryFilter || undefined,
        search: search || undefined
      });
      setTemplates(data || []);
    } catch (err) {
      console.error('Failed to fetch templates:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTemplates();
  }, [selectedChannel, categoryFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchTemplates();
  };

  const handleOpenAdd = () => {
    setEditingTemplate(null);
    setFormData({
      name: '',
      category: 'Public Awareness',
      channel: selectedChannel === 'All' ? 'Email' : selectedChannel,
      content: 'Hello {{full_name}}, public awareness alert for {{city}} regarding {{department}}.',
      language: 'en',
      is_active: true
    });
    setIsFormOpen(true);
  };

  const handleOpenEdit = (tpl) => {
    setEditingTemplate(tpl);
    setFormData({
      name: tpl.name || '',
      category: tpl.category || 'Public Awareness',
      channel: tpl.channel || 'Email',
      content: tpl.content || '',
      language: tpl.language || 'en',
      is_active: tpl.is_active !== undefined ? tpl.is_active : true
    });
    setIsFormOpen(true);
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingTemplate) {
        await templateService.updateTemplate(editingTemplate.id, formData);
        setNotice({ type: 'success', msg: 'Template updated successfully.' });
      } else {
        await templateService.createTemplate(formData);
        setNotice({ type: 'success', msg: 'New template created in library.' });
      }
      setIsFormOpen(false);
      fetchTemplates();
    } catch (err) {
      setNotice({ type: 'error', msg: 'Failed to save template.' });
    }
  };

  const handleDeleteTemplate = async (id) => {
    if (!window.confirm('Are you sure you want to delete this template?')) return;
    try {
      await templateService.deleteTemplate(id);
      setNotice({ type: 'success', msg: 'Template deleted.' });
      fetchTemplates();
    } catch (err) {
      setNotice({ type: 'error', msg: 'Failed to delete template.' });
    }
  };

  const handleOpenPreview = async (tpl) => {
    setPreviewTemplate(tpl);
    setIsPreviewOpen(true);
    try {
      const sample = {
        full_name: 'Rajesh Kumar',
        city: 'Mumbai',
        department: 'Public Safety',
        alert_level: 'High'
      };
      const res = await templateService.previewTemplate(tpl.id, sample);
      setPreviewData(res);
    } catch (err) {
      console.error('Failed to preview template:', err);
    }
  };

  const getChannelIcon = (ch) => {
    switch (ch?.toLowerCase()) {
      case 'email': return <Mail className="w-4 h-4 text-blue-600" />;
      case 'sms': return <MessageSquare className="w-4 h-4 text-blue-400" />;
      case 'whatsapp': return <MessageSquare className="w-4 h-4 text-emerald-600" />;
      case 'voice': return <PhoneCall className="w-4 h-4 text-indigo-400" />;
      default: return <FileText className="w-4 h-4 text-blue-600" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <FileText className="w-6 h-6 text-blue-600" />
            <span>Template Library</span>
          </h1>
          <p className="text-sm text-slate-500">Create and manage reusable message templates for Email, SMS, WhatsApp, and Voice broadcasts.</p>
        </div>

        <button
          onClick={handleOpenAdd}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-sm bg-blue-600 text-white hover:opacity-90 shadow-lg shadow-blue-100 transition"
        >
          <Plus className="w-4 h-4" />
          <span>Create New Template</span>
        </button>
      </div>

      {/* Notice Banner */}
      {notice && (
        <div className={`p-4 rounded-2xl flex items-center justify-between border ${
          notice.type === 'success' ? 'bg-emerald-50/40 border-emerald-500/30 text-emerald-300' : 'bg-rose-950/40 border-rose-500/30 text-rose-300'
        }`}>
          <div className="flex items-center gap-2 text-sm font-medium">
            {notice.type === 'success' ? <CheckCircle2 className="w-5 h-5 text-emerald-600" /> : <AlertCircle className="w-5 h-5 text-red-600" />}
            <span>{notice.msg}</span>
          </div>
          <button onClick={() => setNotice(null)} className="hover:opacity-80"><X className="w-4 h-4" /></button>
        </div>
      )}

      {/* Channel Filter Tabs */}
      <div className="flex border-b border-slate-200 space-x-6">
        {['All', 'Email', 'SMS', 'WhatsApp', 'Voice'].map((ch) => (
          <button
            key={ch}
            onClick={() => setSelectedChannel(ch)}
            className={`pb-3 text-sm font-semibold flex items-center gap-2 border-b-2 transition ${
              selectedChannel === ch ? 'border-cyan-400 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            {getChannelIcon(ch)}
            <span>{ch}</span>
          </button>
        ))}
      </div>

      {/* Search Bar */}
      <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-4 rounded-2xl border border-slate-200 flex flex-col md:flex-row gap-4 items-center justify-between">
        <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
          <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3.5" />
          <input
            type="text"
            placeholder="Search templates by name or content keywords..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-blue-500"
          />
        </form>

        <select
          value={categoryFilter}
          onChange={(e) => setCategoryFilter(e.target.value)}
          className="bg-white border border-slate-200 rounded-xl px-3 py-2.5 text-sm text-slate-700 focus:outline-none focus:border-blue-500 w-full md:w-auto"
        >
          <option value="">All Categories</option>
          <option value="Public Awareness">Public Awareness</option>
          <option value="Emergency Alert">Emergency Alert</option>
          <option value="Health & Safety">Health & Safety</option>
          <option value="Civic Advisory">Civic Advisory</option>
        </select>
      </div>

      {/* Templates Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {loading ? (
          <div className="col-span-full py-12 text-center text-slate-500">Loading templates...</div>
        ) : templates.length === 0 ? (
          <div className="col-span-full py-12 text-center text-slate-500">No message templates found in library.</div>
        ) : (
          templates.map((tpl) => (
            <div key={tpl.id} className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-5 rounded-3xl border border-slate-200 flex flex-col justify-between space-y-4 hover:border-slate-300 transition">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-200 text-blue-600 flex items-center gap-1.5">
                    {getChannelIcon(tpl.channel)}
                    <span>{tpl.channel}</span>
                  </span>
                  <span className="text-[11px] text-slate-500">{tpl.category || 'General'}</span>
                </div>
                <h3 className="font-bold text-slate-900 text-base">{tpl.name}</h3>
                <p className="text-xs text-slate-500 line-clamp-3 bg-white p-3 rounded-xl border border-slate-900 font-mono">
                  {tpl.content}
                </p>
              </div>

              {/* Variables Tags */}
              <div className="space-y-3">
                <div className="flex flex-wrap gap-1">
                  {(tpl.variables || []).map((v, i) => (
                    <span key={i} className="px-2 py-0.5 rounded-md text-[10px] font-mono bg-blue-50 text-blue-700 border border-blue-100">
                      {`{{${v}}}`}
                    </span>
                  ))}
                </div>

                <div className="flex items-center justify-between border-t border-slate-200 pt-3 text-xs">
                  <span className="text-slate-500">Language: {tpl.language?.toUpperCase() || 'EN'}</span>
                  <div className="flex items-center gap-2">
                    <button onClick={() => handleOpenPreview(tpl)} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-blue-600 transition" title="Preview Render">
                      <Eye className="w-4 h-4" />
                    </button>
                    <button onClick={() => handleOpenEdit(tpl)} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-blue-400 transition" title="Edit Template">
                      <Edit2 className="w-4 h-4" />
                    </button>
                    <button onClick={() => handleDeleteTemplate(tpl.id)} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-red-600 transition" title="Delete Template">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* CREATE / EDIT TEMPLATE MODAL */}
      {isFormOpen && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 max-w-lg w-full p-6 rounded-3xl border border-slate-200 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <h3 className="text-lg font-bold text-slate-900">
                {editingTemplate ? 'Edit Template' : 'Create New Message Template'}
              </h3>
              <button onClick={() => setIsFormOpen(false)} className="text-slate-500 hover:text-slate-800"><X className="w-5 h-5" /></button>
            </div>

            <form onSubmit={handleFormSubmit} className="space-y-4 text-xs">
              <div>
                <label className="text-slate-700 font-semibold">Template Name</label>
                <input type="text" required value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" placeholder="e.g. Flood Evacuation Alert SMS" />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-slate-700 font-semibold">Channel</label>
                  <select value={formData.channel} onChange={(e) => setFormData({ ...formData, channel: e.target.value })} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500">
                    <option value="Email">Email</option>
                    <option value="SMS">SMS</option>
                    <option value="WhatsApp">WhatsApp</option>
                    <option value="Voice">Voice / IVR</option>
                  </select>
                </div>

                <div>
                  <label className="text-slate-700 font-semibold">Category</label>
                  <input type="text" value={formData.category} onChange={(e) => setFormData({ ...formData, category: e.target.value })} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" placeholder="e.g. Emergency Alert" />
                </div>
              </div>

              <div>
                <label className="text-slate-700 font-semibold">Template Content (Use `{{variable}}` for dynamic tags)</label>
                <textarea rows="5" required value={formData.content} onChange={(e) => setFormData({ ...formData, content: e.target.value })} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-3 text-slate-900 font-mono text-xs focus:outline-none focus:border-blue-500" />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setIsFormOpen(false)} className="px-4 py-2 rounded-xl text-slate-500 hover:bg-slate-200">Cancel</button>
                <button type="submit" className="px-5 py-2.5 rounded-xl font-semibold bg-blue-600 text-white hover:opacity-90">Save Template</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* PREVIEW MODAL */}
      {isPreviewOpen && previewTemplate && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 max-w-md w-full p-6 rounded-3xl border border-slate-200 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <h3 className="text-md font-bold text-slate-900 flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-blue-600" />
                <span>Template Preview Render</span>
              </h3>
              <button onClick={() => setIsPreviewOpen(false)} className="text-slate-500 hover:text-slate-800"><X className="w-5 h-5" /></button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <span className="text-slate-500">Template:</span> <strong>{previewTemplate.name}</strong>
              </div>
              <div className="p-3 rounded-xl bg-white border border-slate-200 font-mono text-slate-700">
                {previewData ? previewData.rendered_content : 'Rendering preview...'}
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button onClick={() => setIsPreviewOpen(false)} className="px-4 py-2 rounded-xl bg-slate-200 text-slate-700 hover:bg-slate-700">Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
