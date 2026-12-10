import React from 'react';
import { AlertCircle } from 'lucide-react';

export const PlaceholderPage = ({ title }) => {
  return (
    <div className="flex flex-col items-center justify-center h-[70vh] space-y-4">
      <div className="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center border border-slate-200 text-slate-400">
        <AlertCircle className="w-8 h-8" />
      </div>
      <h2 className="text-xl font-bold text-slate-800">{title}</h2>
      <p className="text-slate-500 text-sm max-w-sm text-center">
        This module is currently part of the existing platform layout but has not been populated with custom UI for this demonstration.
      </p>
    </div>
  );
};
