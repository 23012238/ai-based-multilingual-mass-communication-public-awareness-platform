import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Lock,
  Mail,
  ArrowRight,
  Eye,
  EyeOff,
  User,
  Building,
  ShieldCheck,
  KeyRound,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  HelpCircle,
  X,
  UserCheck,
  ShieldAlert,
  Clock,
  RefreshCw,
  Check,
  Shield
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { authService } from '../services/authService';

export const Login = () => {
  const [activeTab, setActiveTab] = useState('login'); // 'login' | 'register'
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  // Login state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  // Registration state
  const [regFullName, setRegFullName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regDepartment, setRegDepartment] = useState('Public Awareness');
  const [regRole, setRegRole] = useState('CAMPAIGN_PERSON');
  const [regPassword, setRegPassword] = useState('');
  const [regConfirmPassword, setRegConfirmPassword] = useState('');
  const [showRegPassword, setShowRegPassword] = useState(false);
  const [showRegConfirmPassword, setShowRegConfirmPassword] = useState(false);
  const [regCertify, setRegCertify] = useState(false);

  // Registration OTP Modal state
  const [isRegModalOpen, setIsRegModalOpen] = useState(false);
  const [regOtpStep, setRegOtpStep] = useState(1); // 1: OTP Entry, 2: Success
  const [regOtpDigits, setRegOtpDigits] = useState(['', '', '', '', '', '']);
  const [regTimer, setRegTimer] = useState(120); // 120 seconds countdown
  const [regLoading, setRegLoading] = useState(false);
  const [regLoadingText, setRegLoadingText] = useState('');
  const [regError, setRegError] = useState('');
  const [regSuccessMsg, setRegSuccessMsg] = useState('');
  const [autoRedirectCount, setAutoRedirectCount] = useState(3);

  // OTP Input refs
  const otpInputRefs = useRef([]);

  // OTP Forgot Password Modal state
  const [isForgotModalOpen, setIsForgotModalOpen] = useState(false);
  const [otpStep, setOtpStep] = useState(1); // 1: Email, 2: Code, 3: Password, 4: Success
  const [otpEmail, setOtpEmail] = useState('');
  const [otpCode, setOtpCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [otpTimer, setOtpTimer] = useState(120);
  const [otpLoading, setOtpLoading] = useState(false);
  const [otpLoadingText, setOtpLoadingText] = useState('');
  const [otpError, setOtpError] = useState('');
  const [otpSuccessMsg, setOtpSuccessMsg] = useState('');
  const [forgotAutoRedirect, setForgotAutoRedirect] = useState(3);

  const { login, register, loading, setToken, setUser } = useAuth();
  const navigate = useNavigate();

  // Password Policy Validation for Registration
  const sanitizedRegPass = regPassword.trim();
  const hasLeadingTrailingSpace = regPassword !== sanitizedRegPass;
  const hasInvalidWhitespace = /[\n\r\t]/.test(regPassword);

  const regPassRules = {
    length: sanitizedRegPass.length >= 8 && sanitizedRegPass.length <= 32,
    uppercase: /[A-Z]/.test(sanitizedRegPass),
    lowercase: /[a-z]/.test(sanitizedRegPass),
    number: /[0-9]/.test(sanitizedRegPass),
    special: /[^A-Za-z0-9]/.test(sanitizedRegPass),
    noSpaces: !hasLeadingTrailingSpace && !hasInvalidWhitespace
  };
  const isRegPasswordValid = Object.values(regPassRules).every(Boolean);
  const isRegConfirmMatch = regConfirmPassword.length > 0 && regPassword === regConfirmPassword;

  // Calculate Password Strength Meter Score (Weak / Medium / Strong)
  const calculateStrength = () => {
    if (!sanitizedRegPass) return { label: 'Weak', percent: 0, color: 'bg-rose-500', text: 'text-rose-400' };
    const passedCount = Object.values(regPassRules).filter(Boolean).length;
    if (passedCount <= 2) return { label: 'Weak', percent: 33, color: 'bg-rose-500', text: 'text-rose-400' };
    if (passedCount <= 4) return { label: 'Medium', percent: 66, color: 'bg-amber-500', text: 'text-amber-400' };
    return { label: 'Strong', percent: 100, color: 'bg-emerald-500', text: 'text-emerald-400' };
  };
  const strengthMeter = calculateStrength();

  // Email Masking Helper (e.g. narasimhareddy110705@gmail.com -> nar***********705@gmail.com)
  const maskEmail = (emailStr) => {
    if (!emailStr || !emailStr.includes('@')) return emailStr;
    const [userPart, domain] = emailStr.split('@');
    if (userPart.length <= 4) {
      return `${userPart[0]}***@${domain}`;
    }
    const start = userPart.slice(0, 3);
    const end = userPart.slice(-3);
    const masked = '*'.repeat(Math.max(3, userPart.length - 6));
    return `${start}${masked}${end}@${domain}`;
  };

  // Browser Refresh State Recovery for Registration OTP
  useEffect(() => {
    const savedRegSession = sessionStorage.getItem('reg_otp_session');
    if (savedRegSession) {
      try {
        const parsed = JSON.parse(savedRegSession);
        const remaining = Math.floor((parsed.expiresAt - Date.now()) / 1000);
        if (remaining > 0) {
          setRegEmail(parsed.email);
          setIsRegModalOpen(true);
          setRegTimer(remaining);
        } else {
          sessionStorage.removeItem('reg_otp_session');
        }
      } catch (e) {
        sessionStorage.removeItem('reg_otp_session');
      }
    }
  }, []);

  // Registration OTP Countdown Timer Effect
  useEffect(() => {
    let interval = null;
    if (isRegModalOpen && regOtpStep === 1 && regTimer > 0) {
      interval = setInterval(() => {
        setRegTimer((prev) => {
          if (prev <= 1) {
            clearInterval(interval);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isRegModalOpen, regOtpStep, regTimer]);

  // Step 4 Auto-Redirect Effect for Registration Success (3 seconds)
  useEffect(() => {
    let timer = null;
    if (isRegModalOpen && regOtpStep === 2) {
      timer = setInterval(() => {
        setAutoRedirectCount((prev) => {
          if (prev <= 1) {
            clearInterval(timer);
            handleCloseRegModalAndSwitchToLogin();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => {
      if (timer) clearInterval(timer);
    };
  }, [isRegModalOpen, regOtpStep]);

  // Format Timer as MM:SS
  const formatTimer = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // Handle OTP Individual Box Change & Auto-Focus
  const handleRegOtpDigitChange = (idx, value) => {
    const val = value.replace(/[^0-9]/g, '');
    if (!val && value !== '') return;

    const newDigits = [...regOtpDigits];
    newDigits[idx] = val.slice(-1);
    setRegOtpDigits(newDigits);

    // Auto-focus next box if digit entered
    if (val && idx < 5) {
      otpInputRefs.current[idx + 1]?.focus();
    }
  };

  // Handle KeyDown for Backspace Auto-Move
  const handleRegOtpKeyDown = (idx, e) => {
    if (e.key === 'Backspace') {
      if (!regOtpDigits[idx] && idx > 0) {
        otpInputRefs.current[idx - 1]?.focus();
      }
    }
  };

  // Handle Full 6-Digit Paste
  const handleRegOtpPaste = (e) => {
    e.preventDefault();
    const pasted = e.clipboardData.getData('text').replace(/[^0-9]/g, '').slice(0, 6);
    if (pasted.length === 6) {
      const digits = pasted.split('');
      setRegOtpDigits(digits);
      otpInputRefs.current[5]?.focus();
    }
  };

  // Close Registration Modal & Switch to Sign In Tab
  const handleCloseRegModalAndSwitchToLogin = () => {
    setIsRegModalOpen(false);
    sessionStorage.removeItem('reg_otp_session');
    setRegOtpStep(1);
    setRegOtpDigits(['', '', '', '', '', '']);
    setRegTimer(120);
    setRegLoading(false);
    setRegError('');
    setRegSuccessMsg('');
    setAutoRedirectCount(3);
    setActiveTab('login');
    setEmail(regEmail);
    setPassword(regPassword);
    setSuccessMsg('Account verified & created successfully! You may now sign in.');
  };

  // Handle Registration Initiation Submit (Click "Create Account")
  const handleRegisterInitiateSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');

    if (!regCertify) {
      setError('Please acknowledge authorization certification to proceed.');
      return;
    }
    if (!isRegPasswordValid || !isRegConfirmMatch) {
      setError('Please ensure your password satisfies all security requirements.');
      return;
    }

    setRegLoading(true);
    setRegLoadingText('Sending Verification Code...');
    setRegError('');

    try {
      const res = await authService.initiateRegister({
        full_name: regFullName,
        email: regEmail,
        department: regDepartment,
        role: regRole,
        password: regPassword
      });

      setRegOtpStep(1);
      setRegTimer(120);
      setRegOtpDigits(['', '', '', '', '', '']);
      setRegSuccessMsg(res.message || 'Verification code sent to your email.');
      setIsRegModalOpen(true);

      sessionStorage.setItem(
        'reg_otp_session',
        JSON.stringify({ email: regEmail, expiresAt: Date.now() + 120000 })
      );
    } catch (err) {
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : (detail ? JSON.stringify(detail) : 'Unable to send verification code. Please try again.');
      setError(msg);
      setIsRegModalOpen(false); // STAY ON FORM PAGE!
    } finally {
      setRegLoading(false);
    }
  };

  // Handle Registration OTP Verification Submit
  const handleRegisterVerifySubmit = async (e) => {
    e.preventDefault();
    const fullCode = regOtpDigits.join('');
    if (fullCode.length !== 6) return;

    setRegLoading(true);
    setRegLoadingText('Creating User...');
    setRegError('');

    try {
      await authService.verifyRegister(regEmail, fullCode);
      sessionStorage.removeItem('reg_otp_session');
      setRegOtpStep(2); // Success Step
      setAutoRedirectCount(3);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : (detail ? JSON.stringify(detail) : 'Invalid verification code.');
      setRegError(msg);
    } finally {
      setRegLoading(false);
    }
  };

  // Handle Registration Resend OTP Code
  const handleResendRegCode = async () => {
    setRegLoading(true);
    setRegLoadingText('Sending Verification Code...');
    setRegError('');
    setRegOtpDigits(['', '', '', '', '', '']);

    try {
      const res = await authService.resendRegisterCode(regEmail);
      setRegTimer(120);
      setRegSuccessMsg(res.message || 'Verification code sent to your email.');
      sessionStorage.setItem(
        'reg_otp_session',
        JSON.stringify({ email: regEmail, expiresAt: Date.now() + 120000 })
      );
    } catch (err) {
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : (detail ? JSON.stringify(detail) : 'Unable to resend verification code.');
      setRegError(msg);
    } finally {
      setRegLoading(false);
    }
  };

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    try {
      const data = await login(email, password);
      
      const userRole = data?.user?.role;
      if (userRole === 'ADMIN') {
        navigate('/admin/dashboard');
      } else if (userRole === 'MANAGER' || userRole === 'CAMPAIGN_MANAGER') {
        navigate('/manager/dashboard');
      } else if (userRole === 'CAMPAIGN_PERSON') {
        navigate('/member/dashboard');
      } else {
        navigate('/member/dashboard');
      }
    } catch (err) {
      if (err.response?.status === 403) {
        setError(err.response?.data?.detail || 'Selected role does not match your account role.');
      } else {
        setError('Authentication failed. Please check your credentials.');
      }
      console.error('Login Error:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Multilingual Capability Pills */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar text-[11px] text-slate-600">
          <span className="font-semibold text-slate-700">Supported:</span>
          <span className="px-2 py-0.5 rounded bg-blue-600 border border-blue-500 text-white font-medium">English</span>
          <span className="px-2 py-0.5 rounded bg-white border border-slate-300 text-slate-700">हिंदी</span>
          <span className="px-2 py-0.5 rounded bg-white border border-slate-300 text-slate-700">தமிழ்</span>
          <span className="px-2 py-0.5 rounded bg-white border border-slate-300 text-slate-700">తెలుగు</span>
          <span className="px-2 py-0.5 rounded bg-white border border-slate-300 text-slate-700">বাংলা</span>
        </div>
      </div>

      {/* Auth Mode Tabs */}
      <div className="grid grid-cols-2 p-1 bg-slate-100 rounded-2xl border border-slate-200">
        <button
          type="button"
          onClick={() => { setActiveTab('login'); setError(''); setSuccessMsg(''); }}
          className={`py-2.5 text-xs font-bold rounded-xl transition-all duration-200 flex items-center justify-center gap-2 ${
            activeTab === 'login'
              ? 'bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-lg shadow-cyan-500/20'
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <UserCheck className="w-3.5 h-3.5" />
          <span>Sign In</span>
        </button>
        <button
          type="button"
          onClick={() => { setActiveTab('register'); setError(''); setSuccessMsg(''); }}
          className={`py-2.5 text-xs font-bold rounded-xl transition-all duration-200 flex items-center justify-center gap-2 ${
            activeTab === 'register'
              ? 'bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-lg shadow-cyan-500/20'
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <ShieldAlert className="w-3.5 h-3.5" />
          <span>Create New Account</span>
        </button>
      </div>

      {/* Alert Banners */}
      {error && (
        <div className="p-3.5 bg-rose-950/90 border border-rose-800/80 rounded-2xl text-xs text-rose-200 flex items-start gap-2.5 animate-fadeIn">
          <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
          <div className="flex-1 font-medium">{error}</div>
        </div>
      )}

      {successMsg && (
        <div className="p-3.5 bg-emerald-950/90 border border-emerald-800/80 rounded-2xl text-xs text-emerald-200 flex items-start gap-2.5 animate-fadeIn">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
          <div className="flex-1 font-medium">{successMsg}</div>
        </div>
      )}

      {/* TAB 1: SIGN IN FORM */}
      {activeTab === 'login' && (
        <form onSubmit={handleLoginSubmit} className="space-y-4">
          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
              Officer Email
            </label>
            <div className="flex items-center gap-2.5 bg-white border border-slate-200 rounded-2xl px-3.5 py-3 text-sm focus-within:border-cyan-500/80 transition-all">
              <Mail className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="officer@infosys.com"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs sm:text-sm"
              />
            </div>
          </div>



          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label className="block text-[11px] font-semibold text-slate-700 uppercase tracking-wider">
                Password
              </label>
              <button
                type="button"
                onClick={() => { setIsForgotModalOpen(true); setOtpStep(1); setOtpError(''); setOtpSuccessMsg(''); }}
                className="text-[11px] text-cyan-400 hover:text-cyan-300 hover:underline font-medium transition-colors"
              >
                Forgot Password?
              </button>
            </div>
            <div className="flex items-center gap-2.5 bg-white border border-slate-200 rounded-2xl px-3.5 py-3 text-sm focus-within:border-cyan-500/80 transition-all">
              <Lock className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type={showPassword ? 'text' : 'password'}
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs sm:text-sm"
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-slate-500 hover:text-slate-700 transition-colors focus:outline-none"
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {/* Remember Me Checkbox */}
          <div className="flex items-center justify-between text-xs pt-1">
            <label className="flex items-center gap-2 text-slate-400 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
                className="w-4 h-4 rounded border-slate-800 bg-slate-950 text-cyan-600 focus:ring-cyan-500/40"
              />
              <span>Remember session on this terminal</span>
            </label>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 rounded-2xl bg-gradient-to-r from-blue-600 via-cyan-600 to-teal-500 hover:from-blue-500 hover:to-cyan-500 text-white font-bold text-sm shadow-xl shadow-cyan-500/25 flex items-center justify-center gap-2 transition-all duration-200 group"
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                <span>Authenticating Credentials...</span>
              </span>
            ) : (
              <>
                <span>Sign In to Command Center</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </>
            )}
          </button>

        </form>
      )}

      {/* TAB 2: CREATE NEW ACCOUNT (EMAIL VERIFIED REGISTRATION FORM) */}
      {activeTab === 'register' && (
        <form onSubmit={handleRegisterInitiateSubmit} className="space-y-3.5">
          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1 uppercase tracking-wider">
              Full Name & Rank
            </label>
            <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-2xl px-3.5 py-2.5 text-xs sm:text-sm focus-within:border-cyan-500/80 transition-all">
              <User className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type="text"
                required
                value={regFullName}
                onChange={(e) => setRegFullName(e.target.value)}
                placeholder="Dr. Aris Thorne"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs"
              />
            </div>
          </div>

          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1 uppercase tracking-wider">
              Official Email Address
            </label>
            <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-2xl px-3.5 py-2.5 text-xs sm:text-sm focus-within:border-cyan-500/80 transition-all">
              <Mail className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type="email"
                required
                value={regEmail}
                onChange={(e) => setRegEmail(e.target.value)}
                placeholder="a.thorne@infosys.com"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs"
              />
            </div>
          </div>

          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1 uppercase tracking-wider">
              Platform Role
            </label>
            <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-2xl px-3.5 py-2.5 text-xs sm:text-sm focus-within:border-cyan-500/80 transition-all">
              <ShieldCheck className="w-4 h-4 text-slate-400 shrink-0" />
              <select
                value={regRole}
                onChange={(e) => setRegRole(e.target.value)}
                className="bg-transparent border-none outline-none text-slate-900 w-full text-xs"
              >
                <option value="MANAGER" className="bg-white text-slate-900">Campaign Manager</option>
                <option value="ADMIN" className="bg-white text-slate-900">Admin</option>
                <option value="CAMPAIGN_PERSON" className="bg-white text-slate-900">Campaign Member</option>
              </select>
            </div>
          </div>

          {/* Enter Password with Strength Meter */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1 uppercase tracking-wider">
              Enter Password
            </label>
            <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-2xl px-3.5 py-2.5 text-xs sm:text-sm focus-within:border-cyan-500/80 transition-all">
              <Lock className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type={showRegPassword ? 'text' : 'password'}
                required
                value={regPassword}
                onChange={(e) => setRegPassword(e.target.value)}
                placeholder="Min. 8 characters"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs"
              />
              <button
                type="button"
                onClick={() => setShowRegPassword(!showRegPassword)}
                className="text-slate-500 hover:text-slate-700 transition-colors"
              >
                {showRegPassword ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
              </button>
            </div>

            {/* Live Password Strength Indicator Meter */}
            {regPassword && (
              <div className="mt-2 space-y-1">
                <div className="flex items-center justify-between text-[10px]">
                  <span className="text-slate-400">Password Strength:</span>
                  <span className={`font-bold ${strengthMeter.text}`}>{strengthMeter.label}</span>
                </div>
                <div className="h-1.5 w-full bg-slate-900 rounded-full overflow-hidden">
                  <div
                    className={`h-full transition-all duration-300 ${strengthMeter.color}`}
                    style={{ width: `${strengthMeter.percent}%` }}
                  ></div>
                </div>
              </div>
            )}

            {/* Live 5-Rule Password Checklist */}
            <div className="mt-2 p-2.5 rounded-2xl bg-slate-950 border border-slate-800/80 space-y-1 text-[10px]">
              <div className="text-slate-400 font-semibold mb-0.5">Password Policy Requirements:</div>
              {[
                { key: 'length', text: 'Minimum 8 characters (max 32)' },
                { key: 'uppercase', text: 'One Uppercase Letter (A-Z)' },
                { key: 'lowercase', text: 'One Lowercase Letter (a-z)' },
                { key: 'number', text: 'One Number (0-9)' },
                { key: 'special', text: 'One Special Character (!@#$%^&*)' },
                { key: 'noSpaces', text: 'No leading/trailing spaces or tabs' }
              ].map((rule) => {
                const ok = regPassRules[rule.key];
                return (
                  <div key={rule.key} className={`flex items-center gap-1.5 ${ok ? 'text-emerald-400 font-semibold' : 'text-rose-400'}`}>
                    {ok ? <Check className="w-3 h-3 text-emerald-400" /> : <X className="w-3 h-3 text-rose-400" />}
                    <span>{rule.text}</span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Confirm Password Field */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-700 mb-1 uppercase tracking-wider">
              Confirm Password
            </label>
            <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-2xl px-3.5 py-2.5 text-xs sm:text-sm focus-within:border-cyan-500/80 transition-all">
              <Lock className="w-4 h-4 text-slate-400 shrink-0" />
              <input
                type={showRegConfirmPassword ? 'text' : 'password'}
                required
                value={regConfirmPassword}
                onChange={(e) => setRegConfirmPassword(e.target.value)}
                placeholder="Re-enter password"
                className="bg-transparent border-none outline-none text-slate-900 placeholder-slate-400 w-full text-xs"
              />
              <button
                type="button"
                onClick={() => setShowRegConfirmPassword(!showRegConfirmPassword)}
                className="text-slate-500 hover:text-slate-700 transition-colors"
              >
                {showRegConfirmPassword ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
              </button>
            </div>

            {regConfirmPassword && (
              <div className={`mt-1 text-[10px] font-semibold flex items-center gap-1 ${isRegConfirmMatch ? 'text-emerald-400' : 'text-rose-400'}`}>
                {isRegConfirmMatch ? <Check className="w-3 h-3" /> : <X className="w-3 h-3" />}
                <span>{isRegConfirmMatch ? 'Passwords Match' : 'Passwords Do Not Match'}</span>
              </div>
            )}
          </div>

          <label className="flex items-start gap-2 text-[11px] text-slate-600 cursor-pointer pt-1">
            <input
              type="checkbox"
              required
              checked={regCertify}
              onChange={(e) => setRegCertify(e.target.checked)}
              className="mt-0.5 w-3.5 h-3.5 rounded border-slate-800 bg-slate-950 text-cyan-600 focus:ring-cyan-500/40"
            />
            <span>I certify that I am an authorized officer requesting platform access credentials.</span>
          </label>

          <button
            type="submit"
            disabled={regLoading || !isRegPasswordValid || !isRegConfirmMatch || !regCertify}
            className="w-full py-3.5 rounded-2xl bg-gradient-to-r from-blue-600 via-cyan-600 to-teal-500 hover:from-blue-500 hover:to-cyan-500 disabled:opacity-40 text-white font-bold text-xs shadow-lg shadow-cyan-500/20 flex items-center justify-center gap-2 transition-all duration-200 mt-2"
          >
            {regLoading ? (
              <span className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                <span>{regLoadingText}</span>
              </span>
            ) : (
              <>
                <span>Create Account</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </>
            )}
          </button>
        </form>
      )}

      {/* Security Footer Notice */}
      <div className="text-center pt-2 border-t border-slate-800/80">
        <p className="text-[10px] text-slate-500 flex items-center justify-center gap-1.5">
          <KeyRound className="w-3 h-3 text-cyan-500" />
          Authorized Access Only • Encrypted End-to-End Command Protocol
        </p>
      </div>

      {/* REGISTRATION EMAIL VERIFICATION OTP MODAL */}
      {isRegModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/85 backdrop-blur-md p-4 animate-fadeIn">
          <div className="glass-card w-full max-w-md p-6 rounded-3xl border border-slate-800 space-y-5 shadow-2xl relative">
            <button
              onClick={() => setIsRegModalOpen(false)}
              className="absolute top-4 right-4 text-slate-400 hover:text-slate-100 transition-colors p-1"
            >
              <X className="w-5 h-5" />
            </button>

            {/* Modal Header */}
            <div className="space-y-1">
              <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400 mb-2">
                <Shield className="w-5 h-5" />
              </div>
              <h3 className="text-base font-bold text-slate-100">Verify Email Address</h3>
              <p className="text-xs text-slate-400">
                {regOtpStep === 1 && 'Verification code has been sent to your email.'}
                {regOtpStep === 2 && 'Account created successfully.'}
              </p>
            </div>

            {/* Error Banner */}
            {regError && (
              <div className="p-3.5 bg-rose-950/90 border border-rose-800 rounded-2xl text-xs text-rose-200 flex items-start gap-2.5 animate-fadeIn">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                <div className="flex-1 font-medium">{regError}</div>
              </div>
            )}

            {/* Success Banner */}
            {regSuccessMsg && regOtpStep === 1 && (
              <div className="p-3.5 bg-emerald-950/90 border border-emerald-800 rounded-2xl text-xs text-emerald-300 flex items-start gap-2.5 animate-fadeIn">
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div className="flex-1 font-medium">{regSuccessMsg}</div>
              </div>
            )}

            {/* STEP 1: 6 INDIVIDUAL OTP INPUT BOXES & MASKED EMAIL */}
            {regOtpStep === 1 && (
              <form onSubmit={handleRegisterVerifySubmit} className="space-y-4">
                <div className="p-3 rounded-2xl bg-slate-950 border border-slate-800 text-xs text-slate-300 flex items-center justify-between">
                  <span className="text-slate-400">Recipient Email:</span>
                  <span className="font-bold font-mono text-cyan-400">{maskEmail(regEmail)}</span>
                </div>

                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-[11px] font-semibold text-slate-700 uppercase tracking-wider">
                      6-Digit Verification Code
                    </label>
                    <div className={`flex items-center gap-1 text-xs font-bold font-mono px-2 py-0.5 rounded-lg border ${
                      regTimer > 0 ? 'bg-cyan-950 text-cyan-400 border-cyan-500/30' : 'bg-rose-950 text-rose-400 border-rose-500/30'
                    }`}>
                      <Clock className="w-3.5 h-3.5" />
                      <span>{formatTimer(regTimer)}</span>
                    </div>
                  </div>

                  {/* 6 Individual OTP Input Boxes */}
                  <div className="grid grid-cols-6 gap-2" onPaste={handleRegOtpPaste}>
                    {regOtpDigits.map((digit, idx) => (
                      <input
                        key={idx}
                        ref={(el) => (otpInputRefs.current[idx] = el)}
                        type="text"
                        maxLength={1}
                        inputMode="numeric"
                        pattern="[0-9]*"
                        value={digit}
                        onChange={(e) => handleRegOtpDigitChange(idx, e.target.value)}
                        onKeyDown={(e) => handleRegOtpKeyDown(idx, e)}
                        className="w-full text-center text-xl font-bold font-mono py-3 rounded-xl bg-slate-950 border border-slate-800 text-cyan-400 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500/40"
                      />
                    ))}
                  </div>
                </div>

                {regTimer === 0 && (
                  <div className="p-3 rounded-xl bg-rose-950/60 border border-rose-800/80 text-xs text-rose-300">
                    Verification code expired. Please request a new verification code.
                  </div>
                )}

                <div className="flex items-center justify-between gap-3 pt-2">
                  <button
                    type="button"
                    disabled={regTimer > 0 || regLoading}
                    onClick={handleResendRegCode}
                    className="px-3.5 py-2.5 text-xs font-semibold rounded-xl bg-slate-900 hover:bg-slate-800 text-cyan-400 border border-cyan-500/30 disabled:opacity-40 disabled:border-slate-800 disabled:text-slate-500 flex items-center gap-1.5 transition"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${regLoading ? 'animate-spin' : ''}`} />
                    <span>Resend Verification Code</span>
                  </button>

                  <button
                    type="submit"
                    disabled={regLoading || regOtpDigits.join('').length !== 6 || regTimer === 0}
                    className="px-5 py-2.5 text-xs font-bold rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 disabled:opacity-40 text-white shadow-lg shadow-cyan-600/20 flex items-center gap-2 transition"
                  >
                    {regLoading ? (
                      <>
                        <span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                        <span>{regLoadingText}</span>
                      </>
                    ) : (
                      'Verify Code'
                    )}
                  </button>
                </div>
              </form>
            )}

            {/* STEP 2: REGISTRATION SUCCESS SCREEN & AUTO REDIRECT */}
            {regOtpStep === 2 && (
              <div className="space-y-4 text-center py-3 animate-fadeIn">
                <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 mx-auto">
                  <CheckCircle2 className="w-7 h-7 text-emerald-400" />
                </div>
                <h3 className="text-lg font-bold text-slate-100">Account Created Successfully</h3>
                <p className="text-xs text-slate-400">Your account has been verified successfully.</p>
                <div className="text-xs text-cyan-400 font-semibold font-mono bg-slate-950 p-2.5 rounded-xl border border-slate-800">
                  Redirecting to Sign In in {autoRedirectCount}...
                </div>
                <button
                  type="button"
                  onClick={handleCloseRegModalAndSwitchToLogin}
                  className="w-full py-3 text-xs font-bold rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 transition"
                >
                  Go to Sign In
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ENHANCED FORGOT PASSWORD MODAL */}
      {isForgotModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/85 backdrop-blur-md p-4 animate-fadeIn">
          <div className="glass-card w-full max-w-md p-6 rounded-3xl border border-slate-800 space-y-5 shadow-2xl relative">
            <button
              onClick={() => setIsForgotModalOpen(false)}
              className="absolute top-4 right-4 text-slate-400 hover:text-slate-100 transition-colors p-1"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="space-y-1">
              <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400 mb-2">
                <Shield className="w-5 h-5" />
              </div>
              <h3 className="text-base font-bold text-slate-100">OTP Security Password Reset</h3>
              <p className="text-xs text-slate-400">
                {otpStep === 1 && 'Enter your registered email address to receive a 6-digit verification code.'}
                {otpStep === 2 && `Verification code dispatched to ${maskEmail(otpEmail)}.`}
                {otpStep === 3 && 'Create a new secure password satisfying all complexity requirements.'}
                {otpStep === 4 && 'Password reset completed successfully.'}
              </p>
            </div>

            {otpError && (
              <div className="p-3.5 bg-rose-950/90 border border-rose-800 rounded-2xl text-xs text-rose-200 flex items-start gap-2.5 animate-fadeIn">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                <div className="flex-1 font-medium">{otpError}</div>
              </div>
            )}

            {otpSuccessMsg && (
              <div className="p-3.5 bg-emerald-950/90 border border-emerald-800 rounded-2xl text-xs text-emerald-300 flex items-start gap-2.5 animate-fadeIn">
                <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div className="flex-1 font-medium">{otpSuccessMsg}</div>
              </div>
            )}

            {otpStep === 1 && (
              <form onSubmit={async (e) => {
                e.preventDefault();
                setOtpLoading(true);
                setOtpLoadingText('Sending Verification Code...');
                setOtpError('');
                try {
                  const res = await authService.forgotPassword(otpEmail);
                  setOtpStep(2);
                  setOtpTimer(120);
                  setOtpSuccessMsg(res.message);
                } catch (err) {
                  setOtpError(err.response?.data?.detail || 'Unable to send verification code. Please try again.');
                } finally {
                  setOtpLoading(false);
                }
              }} className="space-y-4">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
                    Registered Email Address
                  </label>
                  <div className="flex items-center gap-2.5 bg-slate-950 border border-slate-800 rounded-2xl px-3.5 py-3 text-xs sm:text-sm focus-within:border-cyan-500">
                    <Mail className="w-4 h-4 text-slate-400 shrink-0" />
                    <input
                      type="email"
                      required
                      value={otpEmail}
                      onChange={(e) => setOtpEmail(e.target.value)}
                      placeholder="officer@infosys.com"
                      className="bg-transparent border-none outline-none text-slate-100 placeholder-slate-400 w-full"
                    />
                  </div>
                </div>

                <div className="flex justify-end gap-3 pt-2">
                  <button
                    type="button"
                    onClick={() => setIsForgotModalOpen(false)}
                    className="px-4 py-2.5 text-xs font-semibold rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-300 transition"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={otpLoading || !otpEmail}
                    className="px-5 py-2.5 text-xs font-bold rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 disabled:opacity-50 text-white shadow-lg shadow-cyan-600/20 flex items-center gap-2 transition"
                  >
                    {otpLoading ? (
                      <>
                        <span className="w-3.5 h-3.5 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                        <span>{otpLoadingText}</span>
                      </>
                    ) : (
                      'Send Verification Code'
                    )}
                  </button>
                </div>
              </form>
            )}

            {otpStep === 2 && (
              <form onSubmit={async (e) => {
                e.preventDefault();
                setOtpLoading(true);
                setOtpLoadingText('Verifying...');
                setOtpError('');
                try {
                  await authService.verifyResetCode(otpEmail, otpCode);
                  setOtpStep(3);
                } catch (err) {
                  setOtpError(err.response?.data?.detail || 'Invalid verification code.');
                } finally {
                  setOtpLoading(false);
                }
              }} className="space-y-4">
                <div className="p-3 rounded-2xl bg-slate-950 border border-slate-800 text-xs text-slate-300 flex items-center justify-between">
                  <span className="text-slate-400">Recipient Email:</span>
                  <span className="font-bold text-cyan-400 font-mono">{maskEmail(otpEmail)}</span>
                </div>

                <div>
                  <div className="flex items-center justify-between mb-1.5">
                    <label className="block text-[11px] font-semibold text-slate-700 uppercase tracking-wider">
                      6-Digit Verification Code
                    </label>
                    <div className={`flex items-center gap-1 text-xs font-bold font-mono px-2 py-0.5 rounded-lg border ${
                      otpTimer > 0 ? 'bg-cyan-950 text-cyan-400 border-cyan-500/30' : 'bg-rose-950 text-rose-400 border-rose-500/30'
                    }`}>
                      <Clock className="w-3.5 h-3.5" />
                      <span>{formatTimer(otpTimer)}</span>
                    </div>
                  </div>

                  <input
                    type="text"
                    required
                    maxLength={6}
                    inputMode="numeric"
                    pattern="[0-9]*"
                    value={otpCode}
                    onChange={(e) => setOtpCode(e.target.value.replace(/[^0-9]/g, ''))}
                    placeholder="483921"
                    className="w-full text-center tracking-[12px] font-mono text-xl py-3 rounded-2xl bg-slate-950 border border-slate-800 text-cyan-400 font-bold focus:outline-none focus:border-cyan-500"
                  />
                </div>

                <div className="flex items-center justify-between gap-3 pt-2">
                  <button
                    type="button"
                    disabled={otpTimer > 0 || otpLoading}
                    onClick={async () => {
                      setOtpLoading(true);
                      try {
                        const res = await authService.resendResetCode(otpEmail);
                        setOtpTimer(120);
                        setOtpSuccessMsg(res.message);
                      } catch (err) {
                        setOtpError(err.response?.data?.detail || 'Unable to resend code.');
                      } finally {
                        setOtpLoading(false);
                      }
                    }}
                    className="px-3.5 py-2.5 text-xs font-semibold rounded-xl bg-slate-900 hover:bg-slate-800 text-cyan-400 border border-cyan-500/30 disabled:opacity-40 flex items-center gap-1.5 transition"
                  >
                    <RefreshCw className={`w-3.5 h-3.5 ${otpLoading ? 'animate-spin' : ''}`} />
                    <span>Resend Code</span>
                  </button>

                  <button
                    type="submit"
                    disabled={otpLoading || otpCode.length !== 6 || otpTimer === 0}
                    className="px-5 py-2.5 text-xs font-bold rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 disabled:opacity-40 text-white shadow-lg shadow-cyan-600/20 flex items-center gap-2 transition"
                  >
                    {otpLoading ? 'Verifying...' : 'Verify Code'}
                  </button>
                </div>
              </form>
            )}

            {otpStep === 3 && (
              <form onSubmit={async (e) => {
                e.preventDefault();
                setOtpLoading(true);
                setOtpLoadingText('Resetting Password...');
                setOtpError('');
                try {
                  await authService.resetPassword(otpEmail, newPassword, confirmPassword);
                  setOtpStep(4);
                } catch (err) {
                  setOtpError(err.response?.data?.detail || 'Failed to reset password.');
                } finally {
                  setOtpLoading(false);
                }
              }} className="space-y-4">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
                    New Password
                  </label>
                  <div className="flex items-center gap-2 bg-slate-950 border border-slate-800 rounded-2xl px-3.5 py-2.5 text-xs">
                    <Lock className="w-4 h-4 text-slate-400 shrink-0" />
                    <input
                      type={showNewPassword ? 'text' : 'password'}
                      required
                      value={newPassword}
                      onChange={(e) => setNewPassword(e.target.value)}
                      placeholder="Enter new password"
                      className="bg-transparent border-none outline-none text-slate-100 placeholder-slate-400 w-full"
                    />
                    <button type="button" onClick={() => setShowNewPassword(!showNewPassword)} className="text-slate-500 hover:text-slate-700">
                      {showNewPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-slate-700 mb-1.5 uppercase tracking-wider">
                    Confirm Password
                  </label>
                  <div className="flex items-center gap-2 bg-slate-950 border border-slate-800 rounded-2xl px-3.5 py-2.5 text-xs">
                    <Lock className="w-4 h-4 text-slate-400 shrink-0" />
                    <input
                      type={showConfirmPassword ? 'text' : 'password'}
                      required
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      placeholder="Confirm new password"
                      className="bg-transparent border-none outline-none text-slate-100 placeholder-slate-400 w-full"
                    />
                    <button type="button" onClick={() => setShowConfirmPassword(!showConfirmPassword)} className="text-slate-500 hover:text-slate-700">
                      {showConfirmPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={otpLoading || !newPassword || newPassword !== confirmPassword}
                  className="w-full py-3 text-xs font-bold rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 disabled:opacity-40 text-white shadow-lg shadow-cyan-600/20 transition"
                >
                  {otpLoading ? 'Resetting Password...' : 'Reset Password'}
                </button>
              </form>
            )}

            {otpStep === 4 && (
              <div className="space-y-4 text-center py-3 animate-fadeIn">
                <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 mx-auto">
                  <CheckCircle2 className="w-7 h-7 text-emerald-400" />
                </div>
                <h3 className="text-lg font-bold text-slate-100">Password Reset Successful</h3>
                <p className="text-xs text-slate-400">Your password has been updated successfully.</p>
                <button
                  type="button"
                  onClick={() => setIsForgotModalOpen(false)}
                  className="w-full py-3 text-xs font-bold rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 transition"
                >
                  Back to Login
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
