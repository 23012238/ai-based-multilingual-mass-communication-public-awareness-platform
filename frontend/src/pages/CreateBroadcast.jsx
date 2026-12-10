import React, { useState, useEffect } from 'react';
import { Send, Sparkles, Globe, Radio, Wand2, CheckCircle2, AlertCircle, ThumbsUp, ThumbsDown } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useCampaigns } from '../hooks/useCampaigns';
import { aiService } from '../services/aiService';
import { campaignService } from '../services/campaignService';

export const CreateBroadcast = () => {
  const navigate = useNavigate();
  const { createCampaign, isCreating } = useCampaigns();

  // Step Tracking: 1 = AI Draft/Create, 2 = Review, 3 = Translation, 4 = Compliance
  const [currentStep, setCurrentStep] = useState(1);
  const [savedCampaignId, setSavedCampaignId] = useState(null);
  const [reviewStatus, setReviewStatus] = useState('AI_DRAFT'); // AI_DRAFT, PENDING_REVIEW, APPROVED, REJECTED

  // Main Form Data
  const [formData, setFormData] = useState({
    title: '',
    category: '', // Removed hardcoded default
    description: '',
    original_text: '',
    ai_generated_text: '',
    source_language: 'en',
    target_languages: ['en', 'hi', 'te', 'ta', 'ml', 'bn'],
    target_channels: ['SMS', 'WhatsApp', 'Email', 'Push Notification'],
    priority: 'MEDIUM'
  });

  // Translation State
  const [aiTranslations, setAiTranslations] = useState([]);
  const [isTranslating, setIsTranslating] = useState(false);
  const [selectedLangs, setSelectedLangs] = useState(['te', 'hi', 'ta']);

  // AI Content Generator State
  const [showAiPanel, setShowAiPanel] = useState(true); // Open by default for better UX
  const [isGenerating, setIsGenerating] = useState(false);
  const [aiForm, setAiForm] = useState({
    campaign_type: '', // Removed hardcoded default
    topic: '',
    audience: [], // Now an array for multi-select
    tone: '',
    language: 'English'
  });
  const [isTopicEditedByUser, setIsTopicEditedByUser] = useState(false);
  const [aiReview, setAiReview] = useState(null);

  // Review State
  const [rejectionReason, setRejectionReason] = useState('');
  const [editedText, setEditedText] = useState('');

  // Compliance State
  const [complianceResult, setComplianceResult] = useState(null);
  const [isCheckingCompliance, setIsCheckingCompliance] = useState(false);
  const [isReady, setIsReady] = useState(false);

  // Assignment State
  const [officers, setOfficers] = useState([]);
  const [selectedOfficerId, setSelectedOfficerId] = useState('');
  const [isAssigning, setIsAssigning] = useState(false);

  // Auto-suggest topic based on title and category
  useEffect(() => {
    if (!isTopicEditedByUser && formData.title && formData.category && aiForm.campaign_type) {
      let suggested = formData.title;
      if (aiForm.campaign_type.includes('Celebration') || aiForm.campaign_type.includes('Day')) {
        if (!suggested.toLowerCase().includes('celebration')) {
          suggested += ' Celebration';
        }
      } else if (aiForm.campaign_type) {
        // Just use the title if we can't make a smart guess, or append the type smartly
        if (!suggested.toLowerCase().includes(aiForm.campaign_type.toLowerCase())) {
          suggested = `${formData.title} - ${aiForm.campaign_type}`;
        }
      }
      setAiForm(prev => ({ ...prev, topic: suggested }));
    }
  }, [formData.title, formData.category, aiForm.campaign_type, isTopicEditedByUser]);

  // Load assignable officers when compliance passes
  useEffect(() => {
    if (complianceResult && complianceResult.status === 'PASS') {
      const fetchOfficers = async () => {
        try {
          const data = await campaignService.getAssignableOfficers();
          setOfficers(data);
        } catch (err) {
          console.error('Failed to load officers', err);
        }
      };
      fetchOfficers();
    }
  }, [complianceResult]);

  const handleAIGenerate = async () => {
    if (!aiForm.topic || aiForm.audience.length === 0) return;
    setIsGenerating(true);
    try {
      // Send ALL selected campaign info as requested
      const enhancedTopic = `Title: ${formData.title} | Domain: ${formData.category} | Topic: ${aiForm.topic}`;
      const payload = {
        ...aiForm,
        audience: aiForm.audience.join(', '),
        topic: enhancedTopic
      };

      const res = await aiService.generateContent(payload);
      setFormData(prev => ({ ...prev, ai_generated_text: res.generated_content, original_text: res.generated_content }));
      setEditedText(res.generated_content);
      setAiReview(res.review);
    } catch (err) {
      console.error(err);
      const backendError = err.response?.data?.detail || err.message;
      alert(`AI Generation failed: ${backendError}`);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSaveDraft = async (e) => {
    e.preventDefault();
    try {
      const res = await createCampaign(formData);
      setSavedCampaignId(res.id);
      setReviewStatus(res.review_status);
      setCurrentStep(2);
    } catch (err) {
      console.error("Save Draft Error:", err);
      const errorMsg = err.response?.data?.detail || err.message;
      alert(`Failed to save campaign: ${errorMsg}`);
    }
  };

  const handleApproveContent = async () => {
    try {
      await campaignService.updateCampaign(savedCampaignId, { original_text: editedText });
      await campaignService.approveContent(savedCampaignId, editedText);
      alert("Content approved successfully!");
      setCurrentStep(3);
    } catch (err) {
      console.error(err);
      alert("Failed to approve content: " + (err.response?.data?.detail || err.message));
    }
  };

  const handleTranslate = async () => {
    setIsTranslating(true);
    try {
      const res = await aiService.translateContent({
        campaign_id: savedCampaignId,
        content: formData.original_text,
        source_language: formData.source_language,
        target_languages: selectedLangs
      });
      const transArray = Object.entries(res.translations).map(([lang, text]) => ({
        language: lang,
        language_name: lang,
        translated_text: text,
        confidence_score: res.fallback_languages.includes(lang) ? 'Fallback' : '0.95',
        is_fallback: res.fallback_languages.includes(lang)
      }));
      setAiTranslations(transArray);
    } catch (err) {
      console.error(err);
      if (err.response && err.response.data && err.response.data.detail) {
        alert("Translation failed: " + err.response.data.detail);
      } else {
        alert("Translation failed");
      }
    } finally {
      setIsTranslating(false);
    }
  };

  const toggleLanguage = (lang) => {
    setSelectedLangs(prev =>
      prev.includes(lang) ? prev.filter(l => l !== lang) : [...prev, lang]
    );
  };

  const toggleAudience = (aud) => {
    setAiForm(prev => ({
      ...prev,
      audience: prev.audience.includes(aud)
        ? prev.audience.filter(a => a !== aud)
        : [...prev.audience, aud]
    }));
  };

  const handleSelectAllAudience = () => {
    if (aiForm.audience.length === AUDIENCE_OPTIONS.length) {
      setAiForm(prev => ({ ...prev, audience: [] }));
    } else {
      setAiForm(prev => ({ ...prev, audience: [...AUDIENCE_OPTIONS] }));
    }
  };

  const handleComplianceCheck = async () => {
    setIsCheckingCompliance(true);
    try {
      const res = await aiService.runComplianceCheck({ campaign_id: savedCampaignId });
      setComplianceResult(res);
    } catch (err) {
      console.error(err);
      alert("Compliance check failed: " + (err.response?.data?.detail || err.message));
    } finally {
      setIsCheckingCompliance(false);
    }
  };

  const handleMarkReady = async () => {
    try {
      setIsAssigning(true);
      await campaignService.markReadyToSend(savedCampaignId);
      setIsReady(true);
      alert("Campaign marked READY TO SEND!");
      navigate('/campaigns');
    } catch (err) {
      console.error(err);
      alert("Failed to process: " + (err.response?.data?.detail || err.message));
    } finally {
      setIsAssigning(false);
    }
  };

  const toggleChannel = (channel) => {
    setFormData(prev => ({
      ...prev,
      target_channels: prev.target_channels.includes(channel)
        ? prev.target_channels.filter(c => c !== channel)
        : [...prev.target_channels, channel]
    }));
  };

  const AUDIENCE_OPTIONS = [
    "General Public", "Students", "School Students", "College Students",
    "Teachers & Educators", "Working Professionals", "Government Employees",
    "Farmers", "Senior Citizens", "Parents & Families", "Women & Children",
    "Rural Communities", "Urban Communities", "Community Leaders",
    "Low-Literacy Audience", "People with Disabilities", "Healthcare Workers",
    "Business Owners", "Job Seekers", "Youth"
  ];

  // Dynamic Validation
  const isFormValid = formData.title && formData.category &&
                      formData.target_channels.length > 0 &&
                      aiForm.campaign_type &&
                      aiForm.audience.length > 0 && aiForm.tone && aiForm.topic;

  const validationError = !isFormValid
    ? "Please complete all required fields (Broadcast Title, Domain Category, at least one Channel, Campaign Type, Audience, Tone, Topic) to proceed."
    : !formData.ai_generated_text
      ? "Please generate smart content before submitting."
      : "";

  return (
    <div className="max-w-4xl mx-auto space-y-6 mb-12">
      <div className="flex items-center gap-3">
        <div className="p-3 rounded-2xl bg-cyan-950 border border-cyan-800 text-blue-600">
          <Send className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Broadcast Campaign Composer</h1>
          <p className="text-sm text-slate-500">Draft, Review, Translate, and Deploy.</p>
        </div>
      </div>

      {currentStep === 1 && (
        <form onSubmit={handleSaveDraft} className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 md:p-8 space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">Broadcast Title <span className="text-red-500">*</span></label>
              <input
                type="text" required value={formData.title}
                onChange={e => setFormData({ ...formData, title: e.target.value })}
                placeholder="Enter campaign title"
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase">Domain Category <span className="text-red-500">*</span></label>
              <select
                required
                value={formData.category}
                onChange={e => setFormData({ ...formData, category: e.target.value })}
                className="w-full bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              >
                <option value="" disabled>Select Domain Category</option>
                <option value="Public Health Advisory">Public Health Advisory</option>
                <option value="Disaster & Weather Alert">Disaster & Weather Alert</option>
                <option value="National Events & Days">National Events & Days</option>
                <option value="Government Services">Government Services</option>
                <option value="Education & Literacy">Education & Literacy</option>
                <option value="Environment & Climate">Environment & Climate</option>
                <option value="Public Safety">Public Safety</option>
                <option value="Road & Traffic Safety">Road & Traffic Safety</option>
                <option value="Agriculture & Farmers">Agriculture & Farmers</option>
                <option value="Employment & Skill Development">Employment & Skill Development</option>
                <option value="Social Welfare">Social Welfare</option>
                <option value="Community Awareness">Community Awareness</option>
                <option value="Emergency Information">Emergency Information</option>
                <option value="Financial Awareness">Financial Awareness</option>
                <option value="Public Infrastructure">Public Infrastructure</option>
                <option value="Civic Awareness">Civic Awareness</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-2 uppercase flex items-center gap-1.5">
              <Radio className="w-4 h-4 text-blue-600" /> Target Communication Channels <span className="text-red-500">*</span>
            </label>
            <div className="flex flex-wrap gap-2">
              {['SMS', 'WhatsApp', 'Email', 'Push Notification', 'Web Broadcast'].map(ch => (
                <button
                  key={ch}
                  type="button"
                  onClick={() => toggleChannel(ch)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-bold border transition-all flex items-center gap-1.5 ${
                    formData.target_channels.includes(ch)
                      ? 'bg-blue-600 border-blue-600 text-white shadow-sm'
                      : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  <span className={`w-2 h-2 rounded-full ${formData.target_channels.includes(ch) ? 'bg-white' : 'bg-slate-300'}`}></span>
                  {ch}
                </button>
              ))}
            </div>
            {formData.target_channels.length === 0 && (
              <p className="text-[11px] text-red-500 mt-1 font-medium">Please select at least one communication channel.</p>
            )}
          </div>

          <div className="bg-slate-50/50 border border-slate-200 rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
                <Wand2 className="w-4 h-4 text-violet-600" />
                AI Campaign Content Generator
              </h3>
              <button
                type="button" onClick={() => setShowAiPanel(!showAiPanel)}
                className="text-xs font-semibold px-3 py-1.5 rounded-lg bg-slate-200 text-slate-700 hover:bg-slate-300"
              >
                {showAiPanel ? 'Hide AI Panel' : 'Open AI Generator'}
              </button>
            </div>

            {showAiPanel && (
              <div className="p-4 bg-white border border-slate-200 rounded-xl space-y-5">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Campaign Type <span className="text-red-500">*</span></label>
                    <select
                      required
                      value={aiForm.campaign_type}
                      onChange={e => setAiForm({ ...aiForm, campaign_type: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5 text-sm text-slate-800 focus:outline-none focus:border-blue-500"
                    >
                      <option value="" disabled>Select Campaign Type</option>
                      <option value="Awareness">Awareness</option>
                      <option value="Emergency Alert">Emergency Alert</option>
                      <option value="Public Announcement">Public Announcement</option>
                      <option value="National Day / Celebration">National Day / Celebration</option>
                      <option value="Government Notification">Government Notification</option>
                      <option value="Health Advisory">Health Advisory</option>
                      <option value="Safety Advisory">Safety Advisory</option>
                      <option value="Educational Campaign">Educational Campaign</option>
                      <option value="Community Notice">Community Notice</option>
                      <option value="Service Announcement">Service Announcement</option>
                      <option value="Event Announcement">Event Announcement</option>
                      <option value="Social Awareness">Social Awareness</option>
                      <option value="Environmental Awareness">Environmental Awareness</option>
                      <option value="Civic Awareness">Civic Awareness</option>
                      <option value="Survey / Feedback">Survey / Feedback</option>
                      <option value="Reminder / Notification">Reminder / Notification</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Tone <span className="text-red-500">*</span></label>
                    <select
                      required
                      value={aiForm.tone}
                      onChange={e => setAiForm({ ...aiForm, tone: e.target.value })}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5 text-sm text-slate-800 focus:outline-none focus:border-blue-500"
                    >
                      <option value="" disabled>Select Tone</option>
                      <option value="Formal">Formal</option>
                      <option value="Friendly">Friendly</option>
                      <option value="Professional">Professional</option>
                      <option value="Informative">Informative</option>
                      <option value="Urgent">Urgent</option>
                      <option value="Patriotic">Patriotic</option>
                      <option value="Motivational">Motivational</option>
                      <option value="Simple">Simple</option>
                      <option value="Compassionate">Compassionate</option>
                    </select>
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Topic <span className="text-red-500">*</span></label>
                    <input
                      type="text"
                      required
                      value={aiForm.topic}
                      onChange={e => {
                        setIsTopicEditedByUser(true);
                        setAiForm({ ...aiForm, topic: e.target.value });
                      }}
                      placeholder="Enter the topic or message subject"
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg px-3 py-2.5 text-sm text-slate-800 focus:outline-none focus:border-blue-500"
                    />
                  </div>

                  <div className="md:col-span-2">
                    <div className="flex justify-between items-center mb-2">
                      <label className="block text-xs font-semibold text-slate-500 uppercase">
                        Audience <span className="text-red-500">*</span> <span className="text-slate-400 normal-case font-normal">(Select one or more audience groups)</span>
                      </label>
                      <button
                        type="button"
                        onClick={handleSelectAllAudience}
                        className="text-xs font-semibold px-3 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg transition-colors"
                      >
                        {aiForm.audience.length === AUDIENCE_OPTIONS.length ? 'Deselect All' : 'Select All'}
                      </button>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {AUDIENCE_OPTIONS.map(aud => (
                        <button
                          key={aud}
                          type="button"
                          onClick={() => toggleAudience(aud)}
                          className={`px-3 py-1.5 rounded-full text-xs font-medium border transition-colors ${
                            aiForm.audience.includes(aud)
                              ? 'bg-blue-600 border-blue-600 text-white shadow-sm'
                              : 'bg-white border-slate-300 text-slate-600 hover:bg-slate-50'
                          }`}
                        >
                          {aud}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    type="button"
                    disabled={!isFormValid || isGenerating}
                    onClick={handleAIGenerate}
                    className="flex items-center gap-2 px-5 py-2.5 bg-purple-600 hover:bg-purple-700 text-white text-sm font-bold rounded-xl disabled:opacity-50 transition-all shadow-md shadow-purple-200"
                  >
                    <Sparkles className="w-4 h-4" /> {isGenerating ? 'Generating...' : 'Generate Smart Content'}
                  </button>
                </div>

                {formData.ai_generated_text && (
                  <div className="mt-4 p-5 border border-purple-200 bg-purple-50/50 rounded-xl space-y-4">
                    <div>
                      <h4 className="text-xs font-bold text-slate-700 mb-2 uppercase">Generated Draft</h4>
                      <p className="text-sm text-slate-900 font-sans p-4 bg-white border border-slate-200 rounded-xl whitespace-pre-wrap leading-relaxed shadow-sm">
                        {formData.ai_generated_text}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {validationError && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-xl text-xs font-medium text-red-600 flex items-center gap-2">
              <AlertCircle className="w-4 h-4" /> {validationError}
            </div>
          )}

          <div className="flex justify-end gap-3 pt-4 border-t border-slate-200">
            <button
              type="submit"
              disabled={isCreating || !isFormValid || !formData.ai_generated_text}
              className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-200 disabled:opacity-50 transition-all"
            >
              {isCreating ? 'Saving...' : 'Save Draft & Submit for Review'}
            </button>
          </div>
        </form>
      )}

      {/* STEP 2: REVIEW PANEL */}
      {currentStep === 2 && (
        <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 p-8 rounded-3xl border border-slate-200 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <h2 className="text-lg font-bold text-slate-900">Communication Team Review</h2>
            <span className={`px-3 py-1 text-xs font-bold rounded-full ${reviewStatus === 'REJECTED' ? 'bg-rose-950 text-red-600' : 'bg-amber-50 text-amber-600'}`}>
              {reviewStatus}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-slate-50 p-4 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase">Title</span>
              <p className="text-sm text-slate-800">{formData.title}</p>
            </div>
            <div className="bg-slate-50 p-4 rounded-xl">
              <span className="text-[10px] text-slate-500 uppercase">Target Audience</span>
              <p className="text-sm text-slate-800">{aiForm.audience.join(', ')}</p>
            </div>
          </div>

          {aiReview && (
            <div className="bg-slate-50/50 border border-slate-200 rounded-xl p-4">
              <h4 className="text-xs font-bold text-slate-700 mb-3 border-b border-slate-200 pb-2">AI Tone & Sentiment Review</h4>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-xs">
                  <span className="block text-slate-500 mb-1">Status</span>
                  <span className={`inline-flex items-center gap-1 font-bold ${aiReview.status === 'PASS' ? 'text-emerald-600' : 'text-red-600'}`}>
                    {aiReview.status === 'PASS' ? <CheckCircle2 className="w-3.5 h-3.5"/> : <AlertCircle className="w-3.5 h-3.5"/>} {aiReview.status}
                  </span>
                </div>
                <div className="text-xs"><span className="block text-slate-500 mb-1">Sentiment</span><span className="font-semibold text-slate-800">{aiReview.sentiment}</span></div>
                <div className="text-xs"><span className="block text-slate-500 mb-1">Tone Analysis</span><span className="font-semibold text-slate-800">{aiReview.tone} ({(aiReview.tone_score * 100).toFixed(0)}%)</span></div>
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-slate-700 uppercase mb-2">Edit English Content</label>
            <textarea
              rows={5} value={editedText} onChange={e => setEditedText(e.target.value)}
              className="w-full bg-white border border-slate-200 rounded-xl p-4 text-sm text-slate-900 focus:outline-none focus:border-blue-500"
            />
          </div>

          {reviewStatus !== 'REJECTED' && (
            <div className="flex justify-end pt-4 border-t border-slate-200 gap-3">
              <button onClick={handleApproveContent} className="px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm shadow-lg shadow-emerald-200 transition-colors flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4"/> Approve & Proceed to Translation
              </button>
            </div>
          )}
        </div>
      )}

      {/* STEP 3: TRANSLATION PANEL */}
      {currentStep === 3 && (
        <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 p-8 rounded-3xl border border-slate-200 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <h2 className="text-lg font-bold text-emerald-600 flex items-center gap-2"><CheckCircle2 className="w-5 h-5"/> Content Approved</h2>
          </div>

          <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 space-y-4">
            <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
              <Globe className="w-4 h-4 text-blue-600" />
              Translate Approved Content
            </h3>

            <div className="flex flex-wrap gap-2">
              {['hi', 'te', 'ta', 'kn', 'ml', 'bn', 'mr'].map(lang => (
                <button
                  key={lang} type="button" onClick={() => toggleLanguage(lang)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold border transition-colors ${selectedLangs.includes(lang) ? 'bg-blue-600 border-blue-600 text-white shadow-sm' : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-50'}`}
                >
                  {lang.toUpperCase()}
                </button>
              ))}
            </div>

            <button onClick={handleTranslate} disabled={isTranslating || selectedLangs.length === 0} className="px-5 py-2.5 bg-blue-700 hover:bg-blue-600 text-white text-xs font-bold rounded-xl disabled:opacity-50 transition-colors shadow-sm">
              {isTranslating ? 'Translating via AI4Bharat...' : 'Translate'}
            </button>
          </div>

          {aiTranslations.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-4 bg-white border border-slate-300 rounded-xl shadow-sm">
                <div className="text-xs font-bold text-emerald-600 mb-2">English (Source)</div>
                <p className="text-sm text-slate-800 whitespace-pre-wrap">{formData.original_text}</p>
              </div>
              {aiTranslations.map(t => (
                <div key={t.language} className={`p-4 bg-white border rounded-xl shadow-sm ${t.is_fallback ? 'border-amber-200 bg-amber-50/30' : 'border-slate-200'}`}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-blue-600">{t.language.toUpperCase()}</span>
                    {t.is_fallback && <span className="text-[10px] bg-amber-100 text-amber-700 px-2 py-0.5 rounded font-medium">English Fallback Used</span>}
                  </div>
                  <p className="text-sm text-slate-800 whitespace-pre-wrap">{t.translated_text}</p>
                </div>
              ))}
            </div>
          )}

          <div className="flex justify-end pt-4 border-t border-slate-200 gap-3">
            <button onClick={() => navigate('/campaigns')} className="px-6 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-sm transition-colors">
              Save & Exit
            </button>
            <button onClick={() => setCurrentStep(4)} disabled={aiTranslations.length === 0} className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-lg shadow-blue-200 disabled:opacity-50 transition-colors">
              Continue to Compliance
            </button>
          </div>
        </div>
      )}

      {/* STEP 4: COMPLIANCE CHECK */}
      {currentStep === 4 && (
        <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 p-8 rounded-3xl border border-slate-200 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-violet-600"/> AI Compliance & Safety Check
            </h2>
          </div>

          {!complianceResult ? (
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-8 text-center space-y-4">
              <p className="text-sm text-slate-600 max-w-md mx-auto">Run a final AI-powered compliance check on the approved content before marking the campaign as ready to send.</p>
              <button onClick={handleComplianceCheck} disabled={isCheckingCompliance} className="px-6 py-3 bg-purple-600 hover:bg-purple-500 text-white font-bold rounded-xl disabled:opacity-50 shadow-md shadow-purple-200 transition-colors">
                {isCheckingCompliance ? 'Running Compliance Check...' : 'Run Compliance Check'}
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <div className={`p-5 border rounded-xl flex items-center justify-between shadow-sm ${complianceResult.status === 'PASS' ? 'bg-emerald-50/50 border-emerald-200' : 'bg-rose-50/50 border-rose-200'}`}>
                <div>
                  <div className="text-xs font-bold text-slate-500 mb-1 uppercase tracking-wide">Compliance Status</div>
                  <div className={`text-lg font-bold flex items-center gap-2 ${complianceResult.status === 'PASS' ? 'text-emerald-600' : 'text-red-600'}`}>
                    {complianceResult.status === 'PASS' ? <CheckCircle2 className="w-5 h-5"/> : <AlertCircle className="w-5 h-5"/>}
                    {complianceResult.status}
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-xs font-bold text-slate-500 mb-1 uppercase tracking-wide">Score</div>
                  <div className={`text-3xl font-black ${complianceResult.score >= 80 ? 'text-emerald-600' : 'text-amber-600'}`}>{complianceResult.score}/100</div>
                </div>
              </div>

              {complianceResult.issues?.length > 0 && (
                <div className="bg-rose-50 border border-rose-200 p-5 rounded-xl">
                  <h4 className="text-xs font-bold text-red-700 mb-2 uppercase tracking-wide">Identified Issues</h4>
                  <ul className="list-disc pl-5 text-sm text-red-800 space-y-1.5">
                    {complianceResult.issues.map((issue, idx) => <li key={idx}>{issue}</li>)}
                  </ul>
                </div>
              )}

              {complianceResult.suggestions?.length > 0 && (
                <div className="bg-blue-50 border border-blue-200 p-5 rounded-xl">
                  <h4 className="text-xs font-bold text-blue-700 mb-2 uppercase tracking-wide">Suggestions for Improvement</h4>
                  <ul className="list-disc pl-5 text-sm text-blue-800 space-y-1.5">
                    {complianceResult.suggestions.map((suggestion, idx) => <li key={idx}>{suggestion}</li>)}
                  </ul>
                </div>
              )}

              {complianceResult.status === 'FAIL' ? (
                <div className="flex justify-between items-center pt-6 border-t border-slate-200">
                  <p className="text-sm text-red-600 flex items-center gap-2 font-medium"><AlertCircle className="w-4 h-4"/> Content needs revision before it can be sent.</p>
                  <button onClick={() => setCurrentStep(2)} className="px-6 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-sm transition-colors">
                    Go Back to Edit
                  </button>
                </div>
              ) : (
                <div className="space-y-6 pt-6 border-t border-slate-200">
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-5">
                    <h3 className="text-sm font-bold text-slate-800 mb-2">Finalize & Mark Ready to Send</h3>
                    <p className="text-sm text-slate-600">The campaign has passed compliance checks and is ready to be dispatched by the system.</p>
                  </div>
                  <div className="flex justify-end">
                    <button onClick={handleMarkReady} disabled={isReady || isAssigning} className="px-8 py-3 rounded-xl bg-gradient-to-r from-emerald-600 to-emerald-500 hover:from-emerald-500 hover:to-emerald-400 text-white font-bold text-sm shadow-lg shadow-emerald-200 disabled:opacity-50 transition-all">
                      {isAssigning ? 'Processing...' : 'Mark Ready for Dispatch'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
