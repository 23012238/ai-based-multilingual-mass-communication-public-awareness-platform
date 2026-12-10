import React from 'react';

export const StatCard = ({ title, value, change, isPositive = true, icon: Icon, color = 'blue' }) => {
  const colorMap = {
    blue: 'from-blue-500/20 to-cyan-500/5 text-blue-400 border-blue-500/30',
    cyan: 'from-blue-100 to-teal-500/5 text-blue-600 border-blue-200',
    emerald: 'from-emerald-500/20 to-green-500/5 text-emerald-600 border-emerald-500/30',
    purple: 'from-purple-500/20 to-indigo-500/5 text-violet-600 border-purple-500/30',
  };

  return (
    <div className="bg-white border border-slate-200 shadow-xl rounded-3xl p-6 p-5 rounded-2xl border border-slate-200 hover:border-slate-300 transition-all duration-300">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</span>
        <div className={`p-2.5 rounded-xl bg-gradient-to-br ${colorMap[color] || colorMap.blue} border`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <div className="mt-4 flex items-baseline justify-between">
        <h3 className="text-2xl lg:text-3xl font-extrabold text-slate-900 tracking-tight">{value}</h3>
        {change && (
          <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${isPositive ? 'bg-emerald-50/80 text-emerald-600 border border-emerald-200' : 'bg-rose-950/80 text-red-600 border border-rose-800/60'}`}>
            {change}
          </span>
        )}
      </div>
    </div>
  );
};
