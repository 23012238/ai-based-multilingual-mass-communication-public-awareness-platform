import React from 'react';
import { Outlet } from 'react-router-dom';
import { Cpu, ShieldCheck, Languages, Radio, Zap, Globe2, Activity } from 'lucide-react';

export const AuthLayout = () => {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col justify-between relative overflow-hidden font-sans">
      {/* Background Decorative Elements */}
      <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-gradient-to-br from-blue-100 via-emerald-50 to-transparent rounded-full blur-3xl pointer-events-none"></div>
      <div className="absolute bottom-0 right-1/4 w-[600px] h-[600px] bg-gradient-to-tr from-violet-100 via-blue-50 to-transparent rounded-full blur-3xl pointer-events-none"></div>
      <div className="absolute inset-0 bg-[linear-gradient(to_right,#e2e8f0_1px,transparent_1px),linear-gradient(to_bottom,#e2e8f0_1px,transparent_1px)] bg-[size:4rem_4rem] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_50%,#000_70%,transparent_100%)] pointer-events-none opacity-50"></div>

      {/* Header Bar */}
      <header className="relative z-20 max-w-7xl w-full mx-auto px-6 py-5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center shadow-md shadow-blue-600/20">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-extrabold text-lg text-slate-900 tracking-tight">MassComm AI</span>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-100 border border-blue-200 text-blue-700">v2.4 Enterprise</span>
            </div>
            <p className="text-[11px] text-slate-500 font-medium">Infosys Multilingual Communication Engine</p>
          </div>
        </div>

        <div className="hidden sm:flex items-center gap-4 text-xs text-slate-500">
          <div className="flex items-center gap-2 bg-white border border-slate-200 px-3 py-1.5 rounded-full shadow-sm">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            <span className="text-slate-700 font-medium">System Online</span>
          </div>
          <div className="flex items-center gap-1.5 bg-white border border-slate-200 px-3 py-1.5 rounded-full shadow-sm">
            <ShieldCheck className="w-4 h-4 text-blue-600" />
            <span className="text-slate-700">ISO 27001 Certified</span>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="relative z-20 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 my-auto flex items-center justify-center lg:justify-between gap-12">
        {/* Left Side Feature Showcase (Desktop Only) */}
        <div className="hidden lg:flex flex-col justify-center max-w-xl space-y-8 pr-4">
          <div className="space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-100 border border-blue-200 text-blue-700 text-xs font-semibold">
              <Zap className="w-3.5 h-3.5" />
              <span>Next-Gen Government & Enterprise Messaging</span>
            </div>
            <h1 className="text-4xl font-extrabold text-slate-900 tracking-tight leading-tight">
              AI-Powered Multilingual Broadcast Command Platform
            </h1>
            <p className="text-slate-600 text-sm leading-relaxed">
              Reach millions of citizens across 22+ regional languages simultaneously. Automated neural voice synthesis, real-time analytics, and instant multi-channel dissemination.
            </p>
          </div>

          {/* Key Feature Cards */}
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
              <div className="w-8 h-8 rounded-lg bg-blue-100 border border-blue-200 flex items-center justify-center text-blue-600">
                <Languages className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-semibold text-slate-900">22+ Indian Languages</h3>
              <p className="text-xs text-slate-500">Instant translation & voice cloning for regional coverage.</p>
            </div>

            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
              <div className="w-8 h-8 rounded-lg bg-emerald-100 border border-emerald-200 flex items-center justify-center text-emerald-600">
                <Radio className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-semibold text-slate-900">Omnichannel Delivery</h3>
              <p className="text-xs text-slate-500">WhatsApp, SMS, Interactive Voice Calls & Social Media.</p>
            </div>

            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
              <div className="w-8 h-8 rounded-lg bg-violet-100 border border-violet-200 flex items-center justify-center text-violet-600">
                <Activity className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-semibold text-slate-900">Real-Time Telemetry</h3>
              <p className="text-xs text-slate-500">Live delivery success, sentiment analysis & feedback tracking.</p>
            </div>

            <div className="p-4 rounded-2xl bg-white border border-slate-200 shadow-sm space-y-2">
              <div className="w-8 h-8 rounded-lg bg-cyan-100 border border-cyan-200 flex items-center justify-center text-cyan-600">
                <Globe2 className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-semibold text-slate-900">High Availability</h3>
              <p className="text-xs text-slate-500">99.99% Uptime with automated failover infrastructure.</p>
            </div>
          </div>
        </div>

        {/* Right Side Outlet Container */}
        <div className="w-full max-w-md">
          <div className="bg-white p-6 sm:p-8 rounded-3xl border border-slate-200 shadow-xl shadow-slate-200/50 relative z-10">
            <Outlet />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-20 max-w-7xl w-full mx-auto px-6 py-4 flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-2 border-t border-slate-200">
        <p>© 2026 Infosys Public Services Platform. All rights reserved.</p>
        <div className="flex items-center gap-4">
          <span className="hover:text-slate-800 cursor-pointer">Security Protocol</span>
          <span>•</span>
          <span className="hover:text-slate-800 cursor-pointer">Privacy Policy</span>
          <span>•</span>
          <span className="hover:text-slate-800 cursor-pointer">System Status</span>
        </div>
      </footer>
    </div>
  );
};
