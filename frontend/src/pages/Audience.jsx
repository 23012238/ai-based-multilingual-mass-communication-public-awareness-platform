import React, { useState, useEffect } from 'react';
import {
  Users,
  UserPlus,
  Upload,
  Search,
  Filter,
  SlidersHorizontal,
  FileSpreadsheet,
  CheckCircle2,
  AlertCircle,
  X,
  Edit2,
  Trash2,
  Eye,
  ChevronLeft,
  ChevronRight,
  Layers,
  Sparkles,
  RefreshCw,
  Mail,
  Phone,
  MapPin,
  Building,
  GraduationCap,
  Briefcase
} from 'lucide-react';
import { audienceService } from '../services/audienceService';

const STATE_CITY_MAP = {
  "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Guntur", "Nellore", "Tirupati", "Kurnool", "Rajahmundry", "Kakinada", "Kadapa", "Anantapur", "Eluru", "Ongole", "Nandyal", "Machilipatnam", "Tenali", "Proddatur", "Chittoor", "Hindupur", "Bhimavaram", "Madanapalle"],
  "Arunachal Pradesh": ["Itanagar", "Tawang", "Ziro", "Pasighat", "Along"],
  "Assam": ["Guwahati", "Silchar", "Dibrugarh", "Jorhat", "Nagaon", "Tinsukia", "Tezpur"],
  "Bihar": ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur", "Purnia", "Darbhanga", "Bihar Sharif", "Arrah", "Begusarai", "Katihar", "Munger", "Chhapra"],
  "Chhattisgarh": ["Raipur", "Bhilai", "Bilaspur", "Korba", "Rajnandgaon", "Raigarh", "Jagdalpur", "Ambikapur"],
  "Delhi": ["New Delhi", "North Delhi", "South Delhi", "East Delhi", "West Delhi"],
  "Goa": ["Panaji", "Margao", "Vasco da Gama", "Mapusa", "Ponda"],
  "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar", "Jamnagar", "Junagadh", "Gandhinagar", "Anand", "Navsari", "Morbi", "Nadiad", "Surendranagar", "Bharuch"],
  "Haryana": ["Faridabad", "Gurugram", "Panipat", "Ambala", "Yamunanagar", "Rohtak", "Hisar", "Karnal", "Sonipat", "Panchkula"],
  "Himachal Pradesh": ["Shimla", "Mandi", "Solan", "Dharamshala", "Palampur", "Baddi"],
  "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro", "Deoghar", "Phusro", "Hazaribagh", "Giridih", "Ramgarh"],
  "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi", "Belagavi", "Gulbarga", "Davanagere", "Bellary", "Vijayapura", "Shivamogga", "Tumkur", "Raichur", "Bidar", "Hospet", "Udupi"],
  "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur", "Kollam", "Kannur", "Alappuzha", "Kottayam", "Palakkad", "Manjeri", "Thalassery", "Ponnani"],
  "Madhya Pradesh": ["Indore", "Bhopal", "Jabalpur", "Gwalior", "Ujjain", "Sagar", "Dewas", "Satna", "Ratlam", "Rewa", "Murwara", "Singrauli", "Burhanpur", "Khandwa", "Morena"],
  "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Thane", "Aurangabad", "Solapur", "Amravati", "Navi Mumbai", "Kolhapur", "Akola", "Ulhasnagar", "Sangli", "Jalgaon", "Nanded", "Dhule", "Latur", "Malegaon"],
  "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela", "Brahmapur", "Sambalpur", "Puri", "Balasore", "Bhadrak", "Baripada"],
  "Punjab": ["Ludhiana", "Amritsar", "Jalandhar", "Patiala", "Bathinda", "Hoshiarpur", "Mohali", "Batala", "Pathankot", "Moga"],
  "Rajasthan": ["Jaipur", "Jodhpur", "Kota", "Bikaner", "Ajmer", "Udaipur", "Bhilwara", "Alwar", "Sikar", "Pali", "Sri Ganganagar"],
  "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Tirunelveli", "Tiruppur", "Vellore", "Erode", "Thoothukkudi", "Dindigul", "Thanjavur", "Ranipet", "Sivakasi", "Karur", "Ooty"],
  "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Khammam", "Karimnagar", "Ramagundam", "Mahbubnagar", "Nalgonda", "Adilabad", "Suryapet", "Miryalaguda"],
  "Uttar Pradesh": ["Lucknow", "Kanpur", "Agra", "Varanasi", "Noida", "Ghaziabad", "Meerut", "Prayagraj", "Bareilly", "Aligarh", "Moradabad", "Saharanpur", "Gorakhpur", "Firozabad", "Jhansi", "Muzaffarnagar", "Mathura-Vrindavan", "Ayodhya", "Rampur", "Shahjahanpur"],
  "West Bengal": ["Kolkata", "Howrah", "Darjeeling", "Siliguri", "Asansol", "Durgapur", "Bardhaman", "Malda", "Baharampur", "Kharagpur", "Shantipur", "Dankuni", "Haldia"]
};

export const Audience = () => {
  const [activeTab, setActiveTab] = useState('directory'); // 'directory' | 'segmentation'
  const [audiences, setAudiences] = useState([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState('');
  const [languageFilter, setLanguageFilter] = useState('');
  const [channelFilter, setChannelFilter] = useState('');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const limit = 10;

  // Selected Audience for Details Modal
  const [selectedAudience, setSelectedAudience] = useState(null);
  const [isDetailsOpen, setIsDetailsOpen] = useState(false);

  // Add/Edit Audience Modal
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingAudience, setEditingAudience] = useState(null);
  const [formData, setFormData] = useState({
    full_name: '',
    first_name: '',
    last_name: '',
    email: '',
    phone_number: '',
    gender: 'Male',
    age: 30,
    occupation: '',
    education: '',
    state: '',
    district: '',
    city: '',
    pincode: '',
    preferred_language: 'hi',
    department: 'Public Awareness',
    team: '',
    preferred_channel: 'SMS',
    engagement_score: 80.0
  });

  // CSV Import Modal
  const [isImportOpen, setIsImportOpen] = useState(false);
  const [importFile, setImportFile] = useState(null);
  const [importLoading, setImportLoading] = useState(false);
  const [importSummary, setImportSummary] = useState(null);

  // Segmentation Engine State
  const [segments, setSegments] = useState([]);
  const [criteria, setCriteria] = useState({
    min_age: '',
    max_age: '',
    genders: [],
    states: [],
    languages: [],
    channels: [],
    min_engagement_score: '',
    logic_operator: 'AND'
  });
  const [previewData, setPreviewData] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [segmentName, setSegmentName] = useState('');
  const [segmentDesc, setSegmentDesc] = useState('');
  const [isSaveSegmentOpen, setIsSaveSegmentOpen] = useState(false);

  // Notification Banner
  const [notice, setNotice] = useState(null);

  const fetchAudiences = async () => {
    setLoading(true);
    try {
      const data = await audienceService.getAudiences({
        skip: (page - 1) * limit,
        limit: limit,
        search: search || undefined,
        language: languageFilter || undefined,
        channel: channelFilter || undefined
      });
      setAudiences(data || []);
      setTotalPages(Math.ceil((data?.length || 1) / limit) || 1);
    } catch (err) {
      console.error('Failed to fetch audiences:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchSegments = async () => {
    try {
      const data = await audienceService.getSegments();
      setSegments(data || []);
    } catch (err) {
      console.error('Failed to fetch segments:', err);
    }
  };

  useEffect(() => {
    fetchAudiences();
  }, [page, languageFilter, channelFilter]);

  useEffect(() => {
    if (activeTab === 'segmentation') {
      fetchSegments();
    }
  }, [activeTab]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchAudiences();
  };

  const handleOpenAddForm = () => {
    setEditingAudience(null);
    setFormData({
      full_name: '',
      first_name: '',
      last_name: '',
      email: '',
      phone_number: '',
      gender: 'Male',
      age: 30,
      occupation: 'Government Services',
      education: 'Bachelor',
      state: 'Maharashtra',
      district: 'Mumbai Suburban',
      city: 'Mumbai',
      pincode: '400001',
      preferred_language: 'hi',
      department: 'Public Awareness',
      team: 'Regional Taskforce',
      preferred_channel: 'SMS',
      engagement_score: 85.0
    });
    setIsFormOpen(true);
  };

  const handleOpenEditForm = (aud) => {
    setEditingAudience(aud);
    setFormData({
      full_name: aud.full_name || '',
      first_name: aud.first_name || '',
      last_name: aud.last_name || '',
      email: aud.email || '',
      phone_number: aud.phone_number || '',
      gender: aud.gender || 'Male',
      age: aud.age || 30,
      occupation: aud.occupation || '',
      education: aud.education || '',
      state: aud.state || '',
      district: aud.district || '',
      city: aud.city || '',
      pincode: aud.pincode || '',
      preferred_language: aud.preferred_language || 'en',
      department: aud.department || '',
      team: aud.team || '',
      preferred_channel: aud.preferred_channel || 'SMS',
      engagement_score: aud.engagement_score || 80.0
    });
    setIsFormOpen(true);
  };

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingAudience) {
        await audienceService.updateAudience(editingAudience.id, formData);
        setNotice({ type: 'success', msg: 'Audience member profile updated successfully.' });
      } else {
        await audienceService.createAudience(formData);
        setNotice({ type: 'success', msg: 'New audience member created successfully.' });
      }
      setIsFormOpen(false);
      fetchAudiences();
    } catch (err) {
      setNotice({ type: 'error', msg: err.response?.data?.detail || 'Failed to save audience profile.' });
    }
  };

  const handleDeleteAudience = async (id) => {
    if (!window.confirm('Are you sure you want to delete this audience profile?')) return;
    try {
      await audienceService.deleteAudience(id);
      setNotice({ type: 'success', msg: 'Audience profile deleted.' });
      fetchAudiences();
    } catch (err) {
      setNotice({ type: 'error', msg: 'Failed to delete audience profile.' });
    }
  };

  const handleImportSubmit = async (e) => {
    e.preventDefault();
    if (!importFile) return;
    setImportLoading(true);
    try {
      const summary = await audienceService.importAudiences(importFile);
      setImportSummary(summary);
      fetchAudiences();
    } catch (err) {
      setNotice({ type: 'error', msg: 'CSV Bulk Import failed. Check file formatting.' });
    } finally {
      setImportLoading(false);
    }
  };

  const handlePreviewSegment = async () => {
    setPreviewLoading(true);
    try {
      const payloadCriteria = {
        min_age: criteria.min_age ? parseInt(criteria.min_age) : None,
        max_age: criteria.max_age ? parseInt(criteria.max_age) : None,
        genders: criteria.genders.length ? criteria.genders : None,
        states: criteria.states.length ? criteria.states : None,
        languages: criteria.languages.length ? criteria.languages : None,
        channels: criteria.channels.length ? criteria.channels : None,
        min_engagement_score: criteria.min_engagement_score ? parseFloat(criteria.min_engagement_score) : None,
        logic_operator: criteria.logic_operator
      };
      const res = await audienceService.previewSegment(payloadCriteria);
      setPreviewData(res);
    } catch (err) {
      console.error('Failed to preview segment:', err);
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleSaveSegment = async (e) => {
    e.preventDefault();
    if (!segmentName) return;
    try {
      await audienceService.createSegment({
        name: segmentName,
        description: segmentDesc,
        criteria: criteria
      });
      setNotice({ type: 'success', msg: `Audience segment "${segmentName}" saved successfully!` });
      setIsSaveSegmentOpen(false);
      setSegmentName('');
      setSegmentDesc('');
      fetchSegments();
    } catch (err) {
      setNotice({ type: 'error', msg: 'Failed to save audience segment.' });
    }
  };

  const handleDeleteSegment = async (id) => {
    if (!window.confirm('Delete this audience segment?')) return;
    try {
      await audienceService.deleteSegment(id);
      fetchSegments();
    } catch (err) {
      setNotice({ type: 'error', msg: 'Failed to delete segment.' });
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Users className="w-6 h-6 text-blue-600" />
            <span>Audience Directory & Segmentation Engine</span>
          </h1>
          <p className="text-sm text-slate-500">Manage 21-attribute citizen demographics, regional zone mapping, and dynamic audience segments.</p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setIsImportOpen(true)}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-sm bg-slate-200 text-slate-800 hover:bg-slate-700 border border-slate-300 transition"
          >
            <Upload className="w-4 h-4 text-blue-600" />
            <span>Bulk CSV/Excel Import</span>
          </button>

          <button
            onClick={handleOpenAddForm}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl font-semibold text-sm bg-blue-600 text-white hover:opacity-90 shadow-lg shadow-blue-100 transition"
          >
            <UserPlus className="w-4 h-4" />
            <span>Add Member Profile</span>
          </button>
        </div>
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
          <button onClick={() => setNotice(null)} className="hover:opacity-80">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Main Tabs Navigation */}
      <div className="flex border-b border-slate-200 space-x-8">
        <button
          onClick={() => setActiveTab('directory')}
          className={`pb-3 text-sm font-semibold flex items-center gap-2 border-b-2 transition ${
            activeTab === 'directory' ? 'border-cyan-400 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <Users className="w-4 h-4" />
          <span>Audience Directory</span>
        </button>

        <button
          onClick={() => setActiveTab('segmentation')}
          className={`pb-3 text-sm font-semibold flex items-center gap-2 border-b-2 transition ${
            activeTab === 'segmentation' ? 'border-cyan-400 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <SlidersHorizontal className="w-4 h-4" />
          <span>Segmentation Engine</span>
        </button>
      </div>

      {/* TAB 1: AUDIENCE DIRECTORY */}
      {activeTab === 'directory' && (
        <div className="space-y-6">
          {/* Search & Filter Bar */}
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-4 rounded-2xl border border-slate-200 flex flex-col md:flex-row gap-4 items-center justify-between">
            <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
              <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3.5" />
              <input
                type="text"
                placeholder="Search by name, email, phone, city, or state..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-blue-500"
              />
            </form>

            <div className="flex items-center gap-3 w-full md:w-auto">
              <select
                value={languageFilter}
                onChange={(e) => { setLanguageFilter(e.target.value); setPage(1); }}
                className="bg-white border border-slate-200 rounded-xl px-3 py-2 text-sm text-slate-700 focus:outline-none focus:border-blue-500"
              >
                <option value="">All Languages</option>
                <option value="hi">Hindi (hi)</option>
                <option value="ta">Tamil (ta)</option>
                <option value="te">Telugu (te)</option>
                <option value="bn">Bengali (bn)</option>
                <option value="mr">Marathi (mr)</option>
                <option value="en">English (en)</option>
              </select>

              <select
                value={channelFilter}
                onChange={(e) => { setChannelFilter(e.target.value); setPage(1); }}
                className="bg-white border border-slate-200 rounded-xl px-3 py-2 text-sm text-slate-700 focus:outline-none focus:border-blue-500"
              >
                <option value="">All Channels</option>
                <option value="SMS">SMS</option>
                <option value="WhatsApp">WhatsApp</option>
                <option value="Email">Email</option>
                <option value="Voice">Voice/IVR</option>
              </select>
            </div>
          </div>

          {/* Directory Table */}
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 rounded-2xl border border-slate-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-white/80 border-b border-slate-200 text-xs text-slate-500 font-semibold uppercase tracking-wider">
                    <th className="py-3.5 px-4">Member Name</th>
                    <th className="py-3.5 px-4">Contact Info</th>
                    <th className="py-3.5 px-4">Demographics</th>
                    <th className="py-3.5 px-4">Geography</th>
                    <th className="py-3.5 px-4">Language & Channel</th>
                    <th className="py-3.5 px-4">Engagement</th>
                    <th className="py-3.5 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 text-sm">
                  {loading ? (
                    <tr>
                      <td colSpan="7" className="py-8 text-center text-slate-500">Loading directory profiles...</td>
                    </tr>
                  ) : audiences.length === 0 ? (
                    <tr>
                      <td colSpan="7" className="py-8 text-center text-slate-500">No audience members found matching criteria.</td>
                    </tr>
                  ) : (
                    audiences.map((aud) => (
                      <tr key={aud.id} className="hover:bg-slate-200/40 transition">
                        <td className="py-3.5 px-4 font-semibold text-slate-900">
                          <div>{aud.full_name}</div>
                          <div className="text-xs text-slate-500 font-normal">{aud.department || 'Public Awareness'}</div>
                        </td>
                        <td className="py-3.5 px-4 text-slate-700">
                          <div className="text-xs flex items-center gap-1.5"><Mail className="w-3 h-3 text-blue-600" />{aud.email || 'N/A'}</div>
                          <div className="text-xs flex items-center gap-1.5 text-slate-500"><Phone className="w-3 h-3 text-emerald-600" />{aud.phone_number || 'N/A'}</div>
                        </td>
                        <td className="py-3.5 px-4 text-xs text-slate-700">
                          <div>{aud.gender || 'Unspecified'}{aud.age ? `, Age ${aud.age}` : ''}</div>
                          <div className="text-slate-500">{aud.occupation || 'Civilian'}</div>
                        </td>
                        <td className="py-3.5 px-4 text-xs text-slate-700">
                          <div>{aud.city ? `${aud.city}, ` : ''}{aud.state || 'India'}</div>
                          <div className="text-slate-500">{aud.pincode ? `PIN: ${aud.pincode}` : aud.country || 'India'}</div>
                        </td>
                        <td className="py-3.5 px-4">
                          <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-cyan-950 text-blue-600 border border-blue-200 uppercase mr-1.5">
                            {aud.preferred_language || 'en'}
                          </span>
                          <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-indigo-950 text-indigo-400 border border-indigo-500/30">
                            {aud.preferred_channel || 'SMS'}
                          </span>
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="flex items-center gap-2">
                            <div className="w-16 bg-slate-200 rounded-full h-2 overflow-hidden">
                              <div className="bg-gradient-to-r from-blue-500 to-cyan-400 h-2 rounded-full" style={{ width: `${Math.min(aud.engagement_score || 0, 100)}%` }}></div>
                            </div>
                            <span className="text-xs font-bold text-blue-600">{aud.engagement_score?.toFixed(1) || '0.0'}%</span>
                          </div>
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <button onClick={() => { setSelectedAudience(aud); setIsDetailsOpen(true); }} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-blue-600 transition" title="View Full Profile">
                              <Eye className="w-4 h-4" />
                            </button>
                            <button onClick={() => handleOpenEditForm(aud)} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-blue-400 transition" title="Edit Profile">
                              <Edit2 className="w-4 h-4" />
                            </button>
                            <button onClick={() => handleDeleteAudience(aud.id)} className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-500 hover:text-red-600 transition" title="Delete Profile">
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls */}
            <div className="p-4 bg-white border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
              <span>Showing Page {page} of {totalPages}</span>
              <div className="flex items-center gap-2">
                <button disabled={page <= 1} onClick={() => setPage(p => Math.max(p - 1, 1))} className="px-3 py-1.5 rounded-lg bg-slate-200 hover:bg-slate-700 disabled:opacity-50 flex items-center gap-1">
                  <ChevronLeft className="w-4 h-4" /> Prev
                </button>
                <button disabled={page >= totalPages} onClick={() => setPage(p => p + 1)} className="px-3 py-1.5 rounded-lg bg-slate-200 hover:bg-slate-700 disabled:opacity-50 flex items-center gap-1">
                  Next <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: SEGMENTATION ENGINE */}
      {activeTab === 'segmentation' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column: Criteria Filter Builder */}
          <div className="lg:col-span-2 bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-6 rounded-3xl border border-slate-200 space-y-5">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <SlidersHorizontal className="w-5 h-5 text-blue-600" />
                <span>Dynamic Criteria Builder</span>
              </h2>
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <span>Logic Operator:</span>
                <select
                  value={criteria.logic_operator}
                  onChange={(e) => setCriteria({ ...criteria, logic_operator: e.target.value })}
                  className="bg-white border border-slate-200 rounded-lg px-2 py-1 text-xs text-blue-600 font-bold"
                >
                  <option value="AND">AND (Match All)</option>
                  <option value="OR">OR (Match Any)</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="text-slate-700 font-semibold">Age Range</label>
                <div className="flex items-center gap-2 mt-1">
                  <input type="number" placeholder="Min Age (e.g. 18)" value={criteria.min_age} onChange={(e) => setCriteria({ ...criteria, min_age: e.target.value })} className="w-full bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" />
                  <span className="text-slate-500">-</span>
                  <input type="number" placeholder="Max Age (e.g. 60)" value={criteria.max_age} onChange={(e) => setCriteria({ ...criteria, max_age: e.target.value })} className="w-full bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" />
                </div>
              </div>

              <div>
                <label className="text-slate-700 font-semibold">Min Engagement Score (%)</label>
                <input type="number" placeholder="e.g. 75" value={criteria.min_engagement_score} onChange={(e) => setCriteria({ ...criteria, min_engagement_score: e.target.value })} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" />
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-3 pt-2">
              <button onClick={handlePreviewSegment} disabled={previewLoading} className="flex-1 py-3 rounded-xl font-semibold text-sm bg-blue-600 text-white flex items-center justify-center gap-2 shadow-lg shadow-blue-100 hover:opacity-90 transition">
                {previewLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                <span>Calculate Live Audience Reach</span>
              </button>

              {previewData && (
                <button onClick={() => setIsSaveSegmentOpen(true)} className="px-5 py-3 rounded-xl font-semibold text-sm bg-emerald-600 hover:bg-emerald-500 text-white transition">
                  Save Segment
                </button>
              )}
            </div>

            {/* Preview Results Banner */}
            {previewData && (
              <div className="p-4 rounded-2xl bg-cyan-950/40 border border-blue-200 flex items-center justify-between">
                <div>
                  <div className="text-xs text-blue-600 font-bold uppercase tracking-wider">Matching Target Audience</div>
                  <div className="text-2xl font-extrabold text-slate-900">{previewData.matching_count} Citizens</div>
                </div>
                <div className="text-right">
                  <div className="text-xs text-slate-500">Estimated Reach</div>
                  <div className="text-xl font-bold text-blue-600">{previewData.estimated_reach_percentage}% Population</div>
                </div>
              </div>
            )}
          </div>

          {/* Right Column: Saved Segments List */}
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-6 rounded-3xl border border-slate-200 space-y-4">
            <h3 className="text-md font-bold text-slate-900 flex items-center gap-2 border-b border-slate-200 pb-3">
              <Layers className="w-4 h-4 text-blue-600" />
              <span>Saved Reusable Segments</span>
            </h3>

            {segments.length === 0 ? (
              <p className="text-xs text-slate-500 py-4 text-center">No saved audience segments yet.</p>
            ) : (
              segments.map((seg) => (
                <div key={seg.id} className="p-3.5 rounded-2xl bg-white border border-slate-200 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-sm text-slate-800">{seg.name}</span>
                    <button onClick={() => handleDeleteSegment(seg.id)} className="text-slate-500 hover:text-red-600">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <p className="text-xs text-slate-500">{seg.description || 'Custom multi-attribute demographic filter.'}</p>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* ADD / EDIT MEMBER MODAL */}
      {isFormOpen && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 shadow-2xl rounded-3xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto space-y-6">
            <div className="flex items-center justify-between border-b border-slate-200 pb-4">
              <h3 className="text-xl font-bold text-slate-900 flex items-center gap-2">
                <UserPlus className="w-5 h-5 text-blue-600" />
                <span>{editingAudience ? 'Edit Member Profile' : 'Add New Audience Member'}</span>
              </h3>
              <button onClick={() => setIsFormOpen(false)} className="text-slate-400 hover:text-slate-600 transition">
                <X className="w-6 h-6" />
              </button>
            </div>

            <form onSubmit={handleFormSubmit} className="space-y-5">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">First Name <span className="text-red-500">*</span></label>
                  <input type="text" required placeholder="e.g. Narasimha" value={formData.first_name} onChange={(e) => setFormData({ ...formData, first_name: e.target.value, full_name: `${e.target.value} ${formData.last_name}` })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" />
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Last Name</label>
                  <input type="text" placeholder="e.g. Reddy" value={formData.last_name} onChange={(e) => setFormData({ ...formData, last_name: e.target.value, full_name: `${formData.first_name} ${e.target.value}` })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Phone Number <span className="text-red-500">*</span></label>
                  <input type="tel" required placeholder="e.g. +91 9876543210" value={formData.phone_number} onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" />
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Email Address</label>
                  <input type="email" placeholder="e.g. user@example.com" value={formData.email} onChange={(e) => setFormData({ ...formData, email: e.target.value })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">State <span className="text-red-500">*</span></label>
                  <input 
                    list="states"
                    required
                    placeholder="Search or enter State"
                    value={formData.state}
                    onChange={(e) => setFormData({ ...formData, state: e.target.value })}
                    className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all"
                  />
                  <datalist id="states">
                    {Object.keys(STATE_CITY_MAP).map(state => (
                      <option key={state} value={state} />
                    ))}
                  </datalist>
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">City <span className="text-red-500">*</span></label>
                  <input 
                    list="cities"
                    required 
                    placeholder="Search or enter City" 
                    value={formData.city} 
                    onChange={(e) => setFormData({ ...formData, city: e.target.value })} 
                    className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" 
                  />
                  <datalist id="cities">
                    {(STATE_CITY_MAP[formData.state] || []).map(city => (
                      <option key={city} value={city} />
                    ))}
                  </datalist>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Preferred Language <span className="text-red-500">*</span></label>
                  <select required value={formData.preferred_language} onChange={(e) => setFormData({ ...formData, preferred_language: e.target.value })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all">
                    <option value="te">Telugu</option>
                    <option value="en">English</option>
                    <option value="hi">Hindi</option>
                    <option value="ta">Tamil</option>
                    <option value="bn">Bengali</option>
                    <option value="mr">Marathi</option>
                  </select>
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Age</label>
                  <input type="number" placeholder="e.g. 28" value={formData.age} onChange={(e) => setFormData({ ...formData, age: e.target.value })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all" />
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-700 mb-1.5 block uppercase tracking-wider">Gender</label>
                  <select value={formData.gender} onChange={(e) => setFormData({ ...formData, gender: e.target.value })} className="w-full bg-slate-50 border border-slate-200 rounded-xl p-3 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all">
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200 mt-6">
                <button type="button" onClick={() => setIsFormOpen(false)} className="px-5 py-2.5 rounded-xl font-semibold text-sm text-slate-600 hover:bg-slate-100 transition">
                  Cancel
                </button>
                <button type="submit" className="px-6 py-2.5 rounded-xl font-semibold text-sm bg-blue-600 text-white hover:bg-blue-700 shadow-lg shadow-blue-600/20 transition">
                  {editingAudience ? 'Save Changes' : 'Create Record'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* CSV IMPORT MODAL */}
      {isImportOpen && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 max-w-lg w-full p-6 rounded-3xl border border-slate-200 space-y-5">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <FileSpreadsheet className="w-5 h-5 text-blue-600" />
                <span>Bulk CSV / Excel Import</span>
              </h3>
              <button onClick={() => setIsImportOpen(false)} className="text-slate-500 hover:text-slate-800"><X className="w-5 h-5" /></button>
            </div>

            <form onSubmit={handleImportSubmit} className="space-y-4">
              <div className="p-6 rounded-2xl border-2 border-dashed border-slate-200 hover:border-blue-500/50 transition text-center bg-white/50">
                <Upload className="w-8 h-8 text-blue-600 mx-auto mb-2" />
                <p className="text-xs text-slate-700 font-semibold mb-1">Select CSV or Excel file</p>
                <p className="text-[11px] text-slate-500 mb-3">Columns: full_name, email, phone_number, state, city, preferred_language</p>
                <input type="file" accept=".csv,.xlsx" onChange={(e) => setImportFile(e.target.files[0])} className="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-slate-200 file:text-blue-600 hover:file:bg-slate-700" />
              </div>

              {importSummary && (
                <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-1 text-xs">
                  <div className="font-bold text-emerald-600">Import Processed Successfully:</div>
                  <div>Total Processed: <strong>{importSummary.total_processed}</strong></div>
                  <div>Imported New: <strong className="text-emerald-600">{importSummary.imported_count}</strong></div>
                  <div>Updated Existing: <strong className="text-blue-600">{importSummary.updated_count}</strong></div>
                  <div>Duplicates Handled: <strong>{importSummary.duplicate_count}</strong></div>
                </div>
              )}

              <div className="flex items-center justify-end gap-3 pt-2">
                <button type="button" onClick={() => setIsImportOpen(false)} className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:bg-slate-200">Close</button>
                <button type="submit" disabled={!importFile || importLoading} className="px-5 py-2.5 rounded-xl font-semibold text-xs bg-blue-600 text-white hover:opacity-90 disabled:opacity-50">
                  {importLoading ? 'Processing File...' : 'Upload & Start Import'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* SAVE SEGMENT MODAL */}
      {isSaveSegmentOpen && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 max-w-md w-full p-6 rounded-3xl border border-slate-200 space-y-4">
            <h3 className="text-md font-bold text-slate-900">Save Reusable Audience Segment</h3>
            <form onSubmit={handleSaveSegment} className="space-y-3 text-xs">
              <div>
                <label className="text-slate-700 font-semibold">Segment Name</label>
                <input type="text" required placeholder="e.g. Coastal Flood High Risk Zone" value={segmentName} onChange={(e) => setSegmentName(e.target.value)} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" />
              </div>
              <div>
                <label className="text-slate-700 font-semibold">Description</label>
                <textarea rows="2" placeholder="Optional notes regarding segment rules..." value={segmentDesc} onChange={(e) => setSegmentDesc(e.target.value)} className="w-full mt-1 bg-white border border-slate-200 rounded-xl p-2.5 text-slate-900 focus:outline-none focus:border-blue-500" />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setIsSaveSegmentOpen(false)} className="px-3 py-1.5 rounded-lg text-slate-500 hover:bg-slate-200">Cancel</button>
                <button type="submit" className="px-4 py-2 rounded-xl font-semibold bg-emerald-600 text-white hover:bg-emerald-500">Save Segment</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
