import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  Building,
  LayoutDashboard,
  Megaphone,
  Send,
  BarChart3,
  Users,
  FileText,
  Settings,
  Cpu,
  ShieldCheck,
  Activity,
  MessageSquare,
  Calendar,
  Globe2,
  CheckSquare,
  Network,
  AlignLeft,
  SmilePlus
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

const adminNav = [
  { name: 'Dashboard', to: '/admin/dashboard', icon: LayoutDashboard },
  { name: 'Users', to: '/users', icon: Users },
  { name: 'Roles & Permissions', to: '/roles', icon: ShieldCheck },
  { name: 'Organizations', to: '/organizations', icon: Building },
  { name: 'Campaigns', to: '/campaigns', icon: Megaphone },
  { name: 'Create Campaign', to: '/create-broadcast', icon: Send },

  { name: 'Audiences', to: '/audience', icon: Users },
  { name: 'Templates', to: '/templates', icon: FileText },
  { name: 'Analytics', to: '/analytics', icon: BarChart3 },
  { name: 'Delivery Tracking', to: '/delivery-tracking', icon: Activity },
  { name: 'Feedback & Sentiment', to: '/feedback', icon: MessageSquare },
  { name: 'System Settings', to: '/settings', icon: Settings },
];

const managerNav = [
  { name: 'Dashboard', to: '/manager/dashboard', icon: LayoutDashboard },
  { name: 'Campaigns', to: '/campaigns', icon: Megaphone },
  { name: 'Create Campaign', to: '/create-broadcast', icon: Send },
  { name: 'Audiences', to: '/audience', icon: Users },
  { name: 'Templates', to: '/templates', icon: FileText },
  { name: 'Delivery Tracking', to: '/delivery-tracking', icon: Activity },
  { name: 'Analytics', to: '/analytics', icon: BarChart3 },
  { name: 'Feedback & Sentiment', to: '/feedback', icon: MessageSquare },
];

const campaignMemberNav = [
  { name: 'Dashboard', to: '/member/dashboard', icon: LayoutDashboard },
  { name: 'My Campaigns', to: '/campaigns', icon: Megaphone },
  { name: 'Create Campaign', to: '/create-broadcast', icon: Send },

  { name: 'Templates', to: '/templates', icon: FileText },
  { name: 'Delivery Tracking', to: '/delivery-tracking', icon: Activity },
  { name: 'Feedback & Sentiment', to: '/feedback', icon: MessageSquare },
  { name: 'Analytics', to: '/analytics', icon: BarChart3 },
];

export const Sidebar = () => {
  const { user } = useAuth();
  const userRole = user?.role || 'CAMPAIGN_PERSON';

  let filteredNavigation = campaignMemberNav;
  if (userRole === 'ADMIN') {
    filteredNavigation = adminNav;
  } else if (userRole === 'MANAGER') {
    filteredNavigation = managerNav;
  }

  return (
    <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col justify-between hidden md:flex h-full">
      <div className="flex flex-col flex-1 min-h-0">
        {/* Brand Header */}
        <div className="h-16 shrink-0 px-6 flex items-center gap-3 border-b border-slate-800">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-cyan-500 via-blue-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-slate-100 text-sm leading-tight tracking-tight">MassComm AI</h1>
            <p className="text-[10px] text-cyan-400 font-semibold tracking-wider uppercase">Infosys Platform</p>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 overflow-y-auto p-4 space-y-1.5">
          {filteredNavigation.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.name}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-xl font-medium text-sm transition-all duration-200 ${
                    isActive
                      ? 'bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-md shadow-cyan-500/10 font-semibold'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/60'
                  }`
                }
              >
                <Icon className="w-4 h-4" />
                <span>{item.name}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* Footer Info Box */}
      <div className="shrink-0 p-4 m-4 rounded-xl bg-slate-950/80 border border-slate-800">
        <div className="flex items-center gap-2 text-cyan-400 text-xs font-semibold mb-1">
          <ShieldCheck className="w-4 h-4" />
          <span>Enterprise Ready</span>
        </div>
        <p className="text-[11px] text-slate-400 leading-snug">
          Multilingual dispatch gateway online with async queue processing.
        </p>
      </div>
    </aside>
  );
};
