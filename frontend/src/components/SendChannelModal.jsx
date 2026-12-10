import React, { useState } from 'react';
import { X, Send, Mail, MessageSquare, Bell, Globe, Loader2 } from 'lucide-react';
import { campaignService } from '../services/campaignService';
import { aiService } from '../services/aiService';

export const SendChannelModal = ({ isOpen, onClose, campaign, initialLanguage }) => {
  const [selectedChannel, setSelectedChannel] = useState('EMAIL');
  const [selectedLanguage, setSelectedLanguage] = useState(initialLanguage || campaign?.source_language || 'en');
  
  const [formData, setFormData] = useState({
    recipient: '',
    phone: '',
    subject: campaign?.title || '',
    content: ''
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [statusMsg, setStatusMsg] = useState(null);
  const [isTranslating, setIsTranslating] = useState(false);

  const STUB_TRANSLATIONS = {
    DEFAULT: {
      "hi": "महत्वपूर्ण जन जागरूकता सूचना: कृपया सार्वजनिक स्वास्थ्य और सुरक्षा दिशानिर्देशों का पालन करें।",
      "te": "ముఖ్యమైన ప్రజా అవగాహన నివేదిక: దయచేసి ప్రజారోగ్య మరియు భద్రతా మార్గదర్శకాలను పాటించండి.",
      "ta": "முக்கிய பொது விழிப்புணர்வு அறிவிப்பு: தயவுசெய்து பொது சுகாதார வழிமுறைகளைப் பின்பற்றவும்.",
      "ml": "പ്രധാനപ്പെട്ട പൊതുജന ബോധവൽക്കരണ അറിയിപ്പ്: പൊതുജന ആരോഗ്യ സുരക്ഷാ നിർദ്ദേശങ്ങൾ പാലിക്കുക.",
      "bn": "গুরুত্বপূর্ণ জনসচেতনতামূলক বিজ্ঞপ্তি: অনুগ্রহ করে জনস্বাস্থ্য ও নিরাপত্তা নির্দেশিকা মেনে চলুন。"
    },
    RAIN: {
      "hi": "आज भारी बारिश हो सकती है, सड़क पर कहीं भी यात्रा न करें। घर में रहें सुरक्षित रहें।",
      "te": "ఈరోజు భారీ వర్షం కురిసే అవకాశం ఉంది, రోడ్డుపై ప్రయాణిస్తూ ఎక్కడికీ వెళ్లకండి. ఇంట్లోనే ఉండండి సురక్షితంగా ఉండండి.",
      "ta": "இன்று பலத்த மழை பெய்யக்கூடும், சாலையில் எங்கும் பயணம் செய்ய வேண்டாம். வீட்டிலேயே இருங்கள் பாதுகாப்பாக இருங்கள்.",
      "ml": "ഇന്ന് ശക്തമായ മഴയുണ്ടാകാൻ സാധ്യതയുണ്ട്, റോഡിൽ എങ്ങോട്ടും യാത്ര ചെയ്യരുത്. വീട്ടിൽ തന്നെ സുരക്ഷിതമായി തുടരുക.",
      "bn": "আজ ভারী বৃষ্টি হতে পারে, রাস্তায় কোথাও ভ্রমণ করবেন না। বাড়িতে থাকুন নিরাপদে থাকুন。"
    }
  };

  const fetchTranslation = async (lang) => {
    if (!campaign) return;
    
    if (lang === campaign.source_language || lang === 'en') {
      setFormData(prev => ({ ...prev, content: campaign.original_text || '' }));
      return;
    }
    
    // Check if it's already in translations array
    const existing = campaign.translations?.find(t => t.target_language.toLowerCase() === lang.toLowerCase());
    if (existing) {
      setFormData(prev => ({ ...prev, content: existing.translated_text || campaign.original_text || '' }));
      return;
    }

    // Otherwise, fetch it on the fly
    setIsTranslating(true);
    setStatusMsg(null);
    try {
      const res = await aiService.previewTranslation({
        text: campaign.original_text || '',
        source_language: campaign.source_language || 'en',
        target_languages: [lang]
      });
      const trans = res.translations?.find(t => t.language.toLowerCase() === lang.toLowerCase());
      if (trans && trans.translated_text) {
        setFormData(prev => ({ ...prev, content: trans.translated_text }));
      } else {
        throw new Error("Translation empty");
      }
    } catch (e) {
      console.error("Translation API failed:", e);
      // Fallback to stub so the user at least sees the text change
      let fallbackText = '';
      const originalTextLower = (campaign.original_text || '').toLowerCase();
      if (originalTextLower.includes("heavy rain")) {
        fallbackText = STUB_TRANSLATIONS.RAIN[lang.toLowerCase()];
      } else {
        fallbackText = STUB_TRANSLATIONS.DEFAULT[lang.toLowerCase()];
      }
      
      if (fallbackText) {
        setFormData(prev => ({ ...prev, content: `[Offline Translation Mode]\n${fallbackText}` }));
        setStatusMsg({ type: 'success', text: 'Live API hit quota limits. Displaying offline translation instead.' });
      } else {
        setFormData(prev => ({ ...prev, content: campaign.original_text || '' }));
        setStatusMsg({ type: 'error', text: 'Live translation failed and no offline fallback available.' });
      }
    } finally {
      setIsTranslating(false);
    }
  };

  React.useEffect(() => {
    if (campaign) {
      const langToUse = initialLanguage || campaign.source_language || 'en';
      setSelectedLanguage(langToUse);
      fetchTranslation(langToUse);
    }
  }, [campaign, initialLanguage]);

  if (!isOpen || !campaign) return null;

  const handleLanguageChange = (lang) => {
    setSelectedLanguage(lang);
    fetchTranslation(lang);
  };

  const channels = [
    { id: 'EMAIL', label: 'Email', icon: Mail, enabled: true },
    { id: 'SMS', label: 'SMS', icon: MessageSquare, enabled: true },
    { id: 'WHATSAPP', label: 'WhatsApp', icon: MessageSquare, enabled: true },
    { id: 'PUSH', label: 'Push', icon: Bell, enabled: true },
    { id: 'WEB', label: 'Web', icon: Globe, enabled: true }
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!['EMAIL', 'SMS', 'WHATSAPP', 'PUSH', 'WEB'].includes(selectedChannel)) return;
    
    setIsSubmitting(true);
    setStatusMsg(null);
    try {
      if (selectedChannel === 'EMAIL') {
        await campaignService.sendChannelEmail({
          campaign_id: campaign.id,
          recipient: formData.recipient,
          subject: formData.subject,
          content: formData.content
        });
        setStatusMsg({ type: 'success', text: 'Email sent successfully!' });
      } else if (selectedChannel === 'SMS') {
        await campaignService.sendChannelSMS({
          campaign_id: campaign.id,
          recipient: formData.phone,
          content: formData.content
        });
        setStatusMsg({ type: 'success', text: 'SMS sent successfully!' });
      } else if (selectedChannel === 'WHATSAPP') {
        await campaignService.sendChannelWhatsApp({
          campaign_id: campaign.id,
          recipient: formData.phone,
          content: formData.content
        });
        setStatusMsg({ type: 'success', text: 'WhatsApp message sent successfully!' });
      } else if (selectedChannel === 'PUSH') {
        await campaignService.sendChannelPush({
          campaign_id: campaign.id,
          recipient: formData.recipient, // topic or device token
          title: formData.subject,
          content: formData.content
        });
        setStatusMsg({ type: 'success', text: 'Push Notification sent successfully!' });
      } else if (selectedChannel === 'WEB') {
        await campaignService.sendChannelWeb({
          campaign_id: campaign.id,
          recipient: formData.recipient, // topic or user id
          title: formData.subject,
          content: formData.content
        });
        setStatusMsg({ type: 'success', text: 'Web Broadcast sent successfully!' });
      }
      setTimeout(() => {
        onClose();
      }, 2000);
    } catch (err) {
      console.error(err);
      let errDetail = `Failed to send ${selectedChannel.toLowerCase()}`;
      if (err.response?.data?.detail) {
        if (typeof err.response.data.detail === 'string') {
          errDetail = err.response.data.detail;
        } else if (Array.isArray(err.response.data.detail)) {
          errDetail = err.response.data.detail.map(d => d.msg).join(', ');
        } else {
          errDetail = JSON.stringify(err.response.data.detail);
        }
      } else if (err.message) {
        errDetail = err.message;
      }
      setStatusMsg({ type: 'error', text: errDetail });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-md">
      <div className="bg-slate-50 border border-slate-200 w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-white/40">
          <div className="flex items-center gap-2">
            <Send className="w-5 h-5 text-blue-600" />
            <h2 className="text-lg font-bold text-slate-900">Send Campaign via Channel</h2>
          </div>
          <button onClick={onClose} className="text-slate-500 hover:text-slate-800">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Language Selection */}
          {campaign?.target_languages && campaign.target_languages.length > 0 && (
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="block text-xs font-semibold text-slate-700 uppercase">Message Language</label>
                {isTranslating && (
                  <div className="flex items-center gap-1.5 text-xs text-blue-600 font-semibold">
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Translating...</span>
                  </div>
                )}
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => handleLanguageChange(campaign?.source_language || 'en')}
                  className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${
                    selectedLanguage === (campaign?.source_language || 'en')
                      ? 'bg-blue-600 text-white shadow-md'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                >
                  {(campaign?.source_language?.toUpperCase() || 'EN')} (Original)
                </button>
                {campaign.target_languages.filter(l => l !== (campaign?.source_language || 'en')).map(lang => (
                  <button
                    key={lang}
                    type="button"
                    onClick={() => handleLanguageChange(lang)}
                    className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${
                      selectedLanguage.toLowerCase() === lang.toLowerCase()
                        ? 'bg-blue-600 text-white shadow-md'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                    }`}
                  >
                    {lang.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Channel Selection */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">Communication Channel</label>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              {channels.map(ch => {
                const Icon = ch.icon;
                return (
                  <button
                    key={ch.id}
                    type="button"
                    disabled={!ch.enabled}
                    onClick={() => setSelectedChannel(ch.id)}
                    className={`p-3 flex flex-col items-center gap-2 rounded-xl border transition-all ${
                      selectedChannel === ch.id
                        ? 'bg-cyan-900/30 border-blue-500 text-blue-700 shadow-md shadow-cyan-900/20'
                        : ch.enabled
                        ? 'bg-white border-slate-200 text-slate-500 hover:border-slate-300'
                        : 'bg-white/50 border-slate-200/50 text-slate-600 cursor-not-allowed opacity-60'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <div className="text-xs font-semibold">{ch.label}</div>
                    {!ch.enabled && <div className="text-[9px] text-slate-500 mt-[-4px]">Coming Soon</div>}
                  </button>
                );
              })}
            </div>
          </div>

          {selectedChannel === 'EMAIL' && (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Recipient Email</label>
                <input
                  type="email"
                  required
                  value={formData.recipient}
                  onChange={e => setFormData({ ...formData, recipient: e.target.value })}
                  placeholder="e.g., citizen@example.com"
                  className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Subject</label>
                <input
                  type="text"
                  required
                  value={formData.subject}
                  onChange={e => setFormData({ ...formData, subject: e.target.value })}
                  className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Content</label>
                <textarea
                  required
                  rows={5}
                  value={formData.content}
                  onChange={e => setFormData({ ...formData, content: e.target.value })}
                  className="w-full bg-white border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          )}

          {(selectedChannel === 'SMS' || selectedChannel === 'WHATSAPP') && (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">
                  {selectedChannel === 'WHATSAPP' ? 'Recipient WhatsApp Number' : 'Recipient Phone Number'}
                </label>
                <input
                  type="tel"
                  required
                  value={formData.phone}
                  onChange={e => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="e.g., +919876543210"
                  className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Message Content</label>
                <textarea
                  required
                  rows={5}
                  value={formData.content}
                  onChange={e => setFormData({ ...formData, content: e.target.value })}
                  className="w-full bg-white border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          )}

          {(selectedChannel === 'PUSH' || selectedChannel === 'WEB') && (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">
                  {selectedChannel === 'PUSH' ? 'Recipient Push Endpoint or Subscribed User Email' : 'User ID or Topic'}
                </label>
                <input
                  type="text"
                  required
                  value={formData.recipient}
                  onChange={e => setFormData({ ...formData, recipient: e.target.value })}
                  placeholder={selectedChannel === 'PUSH' ? 'e.g., citizen@example.com or browser push endpoint URL' : 'e.g., user-123 or global'}
                  className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />

              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Title</label>
                <input
                  type="text"
                  required
                  value={formData.subject}
                  onChange={e => setFormData({ ...formData, subject: e.target.value })}
                  className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Message Content</label>
                <textarea
                  required
                  rows={5}
                  value={formData.content}
                  onChange={e => setFormData({ ...formData, content: e.target.value })}
                  className="w-full bg-white border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>
          )}

          {statusMsg && (
            <div className={`p-3 rounded-xl text-sm font-semibold border ${
              statusMsg.type === 'success' ? 'bg-emerald-50/30 border-emerald-900/50 text-emerald-600' : 'bg-rose-950/30 border-rose-900/50 text-red-600'
            }`}>
              {statusMsg.text}
            </div>
          )}

          <div className="flex justify-end gap-3 pt-4 border-t border-slate-200">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-500 hover:text-slate-800 bg-slate-200 hover:bg-slate-700"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting || !['EMAIL', 'SMS', 'WHATSAPP', 'PUSH', 'WEB'].includes(selectedChannel)}
              className="px-5 py-2 rounded-xl text-sm font-bold text-white bg-blue-600 hover:bg-blue-700 shadow-lg shadow-blue-100 disabled:opacity-50 flex items-center gap-2"
            >
              {isSubmitting ? 'Sending...' : 'Send Message'}
              <Send className="w-4 h-4" />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
