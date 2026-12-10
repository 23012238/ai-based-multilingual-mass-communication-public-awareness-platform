import React from 'react';
import { useAuth } from '../hooks/useAuth';
import { AdminDashboard } from './dashboards/AdminDashboard';
import { ManagerDashboard } from './dashboards/ManagerDashboard';
import { CommsDashboard } from './dashboards/CommsDashboard';

export const DashboardRouter = () => {
  const { user } = useAuth();

  if (user?.role === 'ADMIN') {
    return <AdminDashboard />;
  }
  
  if (user?.role === 'MANAGER') {
    return <ManagerDashboard />;
  }
  
  if (user?.role === 'CAMPAIGN_PERSON') {
    return <CommsDashboard />;
  }

  // Fallback if role is not recognized or not yet loaded
  return (
    <div className="flex items-center justify-center h-64 text-slate-500">
      Loading your personalized dashboard...
    </div>
  );
};
