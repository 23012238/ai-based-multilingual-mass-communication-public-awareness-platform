import React, { useState } from 'react';
import { X, Sparkles, Send, Globe, Radio } from 'lucide-react';
import { aiService } from '../services/aiService';

export const CampaignModal = ({ isOpen, onClose, onSubmit, isSubmitting, initialData }) => {
  const [formData, setFormData] = useState({
    title: initialData?.title || initialData?.name || '',
    category: initialData?.category || 'Public Health',
    description: initialData?.description || '',
    original_text: initialData?.original_text || '',
    source_language: initialData?.source_language || 'en',
    target_languages: initialData?.target_languages || ['hi', 'ta', 'te'],
    target_channels: initialData?.target_channels || ['SMS', 'WhatsApp'],
    priority: initialData?.priority || 'MEDIUM'
  });

  const [aiPreviews, setAiPreviews] = useState([]);
  const [isGeneratingAI, setIsGeneratingAI] = useState(false);

  if (!isOpen) return null;

  const handleLanguageToggle = (code) => {
    setFormData(prev => {
      const exists = prev.target_languages.includes(code);
      return {
        ...prev,
        target_languages: exists
          ? prev.target_languages.filter(l => l !== code)
          : [...prev.target_languages, code]
      };
    });
  };

  const handleChannelToggle = (channel) => {
    setFormData(prev => {
      const exists = prev.target_channels.includes(channel);
      return {
        ...prev,
        target_channels: exists
          ? prev.target_channels.filter(c => c !== channel)
          : [...prev.target_channels, channel]
      };
    });
  };

  const handleGenerateAIPreview = async () => {
    if (!formData.original_text) return;
    setIsGeneratingAI(true);
    try {
      const response = await aiService.previewTranslation({
        text: formData.original_text,
        source_language: formData.source_language,
        target_languages: formData.target_languages,
        ai_provider: 'STUB_SERVICE'
      });
      setAiPreviews(response.translations || []);
    } catch (err) {
      console.error(err);
    } finally {
      setIsGeneratingAI(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-md overflow-y-auto">
      <div className="bg-slate-50 border border-slate-200 w-full max-w-3xl rounded-2xl shadow-2xl overflow-hidden my-8">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between bg-white/40">
          <div className="flex items-center gap-2">
            <Send className="w-5 h-5 text-blue-600" />
            <h2 className="text-lg font-bold text-slate-900">Launch Multilingual Public Awareness Broadcast</h2>
          </div>
          <button onClick={onClose} className="text-slate-500 hover:text-slate-800">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Campaign Title</label>
              <input
                type="text"
                required
                value={formData.title}
                onChange={e => setFormData({ ...formData, title: e.target.value })}
                placeholder="e.g., Monsoon Flood Safety Directive"
                className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5 uppercase">Category</label>
              <select
                value={formData.category}
                onChange={e => setFormData({ ...formData, category: e.target.value })}
                className="w-full bg-white border border-slate-200 rounded-xl px-3.5 py-2 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="Public Health">Public Health</option>
                <option value="Disaster Alert">Disaster & Weather Alert</option>
                <option value="Civic Scheme">Civic Scheme Awareness</option>
                <option value="Emergency Broadcast">Emergency Broadcast</option>
              </select>
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label className="block text-xs font-semibold text-slate-700 uppercase">Primary Message (Source Text)</label>
              <button
                type="button"
                onClick={handleGenerateAIPreview}
                disabled={!formData.original_text || isGeneratingAI}
                className="flex items-center gap-1.5 text-xs text-blue-600 hover:text-blue-700 font-semibold disabled:opacity-50"
              >
                <Sparkles className="w-3.5 h-3.5" />
                <span>{isGeneratingAI ? 'Generating AI Translation...' : 'Preview AI Translations'}</span>
              </button>
            </div>
            <textarea
              required
              rows={3}
              value={formData.original_text}
              onChange={e => setFormData({ ...formData, original_text: e.target.value })}
              placeholder="Enter the broadcast message in source language..."
              className="w-full bg-white border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
            />
          </div>

          {/* AI Translation Previews Box */}
          {aiPreviews.length > 0 && (
            <div className="bg-white border border-cyan-900/50 rounded-xl p-4 space-y-2">
              <div className="flex items-center gap-2 text-xs font-bold text-blue-600">
                <Globe className="w-4 h-4" />
                <span>Multilingual AI Translation Output (IndicTrans2 / OpenAI Stubs)</span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs">
                {aiPreviews.map(p => (
                  <div key={p.language} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <span className="font-semibold text-blue-700">{p.language_name}:</span>
                    <p className="text-slate-800 mt-1 font-sans">{p.translated_text}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Target Languages */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">Target Languages (Primary Indian Languages)</label>
            <div className="flex flex-wrap gap-2">
              {[
                { code: 'en', label: 'English' },
                { code: 'hi', label: 'Hindi (हिंदी)' },
                { code: 'te', label: 'Telugu (తెలుగు)' },
                { code: 'ta', label: 'Tamil (தமிழ்)' },
                { code: 'ml', label: 'Malayalam (മലയാളം)' },
                { code: 'bn', label: 'Bengali (বাংলা)' },
              ].map(lang => (
                <button
                  type="button"
                  key={lang.code}
                  onClick={() => handleLanguageToggle(lang.code)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                    formData.target_languages.includes(lang.code)
                      ? 'bg-blue-700 border-cyan-400 text-white shadow-md shadow-blue-100'
                      : 'bg-white border-slate-200 text-slate-500 hover:border-slate-300'
                  }`}
                >
                  {lang.label}
                </button>
              ))}
            </div>
          </div>

          {/* Target Channels */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">Dispatch Channels</label>
            <div className="flex flex-wrap gap-3">
              {['Email', 'SMS', 'WhatsApp', 'IVR Voice', 'Public Display Web'].map(ch => (
                <button
                  type="button"
                  key={ch}
                  onClick={() => handleChannelToggle(ch)}
                  className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border transition-all flex items-center gap-1.5 ${
                    formData.target_channels.includes(ch)
                      ? 'bg-blue-600 border-blue-400 text-white shadow-md'
                      : 'bg-white border-slate-200 text-slate-500 hover:border-slate-300'
                  }`}
                >
                  <Radio className="w-3.5 h-3.5" />
                  <span>{ch}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Submit Actions */}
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
              disabled={isSubmitting}
              className="px-5 py-2 rounded-xl text-sm font-bold text-white bg-blue-600 hover:bg-blue-700 shadow-lg shadow-blue-100 disabled:opacity-50"
            >
              {isSubmitting ? 'Dispatching Broadcast...' : 'Deploy Mass Campaign'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
