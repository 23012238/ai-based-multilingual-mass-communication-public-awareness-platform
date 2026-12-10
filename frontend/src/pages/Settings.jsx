import React from 'react';
import { Settings as SettingsIcon, Cpu, Database, Key } from 'lucide-react';
import { PushNotificationManager } from '../components/PushNotificationManager';

export const Settings = () => {
  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
          <SettingsIcon className="w-6 h-6 text-blue-600" />
          <span>System Configuration & Communication Channels</span>
        </h1>
        <p className="text-sm text-slate-500">Manage browser push notifications, database connections, Redis caching, Celery queues, and AI service provider integration stubs.</p>
      </div>

      <PushNotificationManager />


      <div className="bg-white border border-slate-200 shadow-sm rounded-3xl p-6 p-6 rounded-3xl border border-slate-200 space-y-6">
        <div className="flex items-center gap-3 border-b border-slate-200 pb-4">
          <Cpu className="w-5 h-5 text-blue-600" />
          <h3 className="font-bold text-slate-900">AI Multilingual Engine Integrations (Prepared Interfaces)</h3>
        </div>

        <div className="space-y-4">
          <div className="p-4 rounded-2xl bg-white border border-slate-200 flex items-center justify-between">
            <div>
              <h4 className="font-bold text-slate-800 text-sm">OpenAI API (GPT-4 Multilingual)</h4>
              <p className="text-xs text-slate-500">High precision contextual translation and text simplification.</p>
            </div>
            <span className="px-3 py-1 bg-cyan-950 text-blue-600 text-xs font-bold rounded-full border border-cyan-800">INTERFACE STUB READY</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 flex items-center justify-between">
            <div>
              <h4 className="font-bold text-slate-800 text-sm">AI4Bharat IndicTrans2 Model</h4>
              <p className="text-xs text-slate-500">State-of-the-art neural machine translation for 22 Indic languages.</p>
            </div>
            <span className="px-3 py-1 bg-cyan-950 text-blue-600 text-xs font-bold rounded-full border border-cyan-800">INTERFACE STUB READY</span>
          </div>

          <div className="p-4 rounded-2xl bg-white border border-slate-200 flex items-center justify-between">
            <div>
              <h4 className="font-bold text-slate-800 text-sm">HuggingFace Transformers Pipeline</h4>
              <p className="text-xs text-slate-500">Local or hosted open-source translation models (Opus-MT).</p>
            </div>
            <span className="px-3 py-1 bg-cyan-950 text-blue-600 text-xs font-bold rounded-full border border-cyan-800">INTERFACE STUB READY</span>
          </div>
        </div>
      </div>
    </div>
  );
};
