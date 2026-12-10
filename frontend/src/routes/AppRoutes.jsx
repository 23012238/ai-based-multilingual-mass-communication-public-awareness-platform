import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { DashboardLayout } from '../layouts/DashboardLayout';
import { AuthLayout } from '../layouts/AuthLayout';
import { AdminDashboard } from '../pages/dashboards/AdminDashboard';
import { ManagerDashboard } from '../pages/dashboards/ManagerDashboard';
import { CampaignMemberDashboard } from '../pages/dashboards/CampaignMemberDashboard';
import { PlaceholderPage } from '../pages/PlaceholderPage';
import { Campaigns } from '../pages/Campaigns';
import { CreateBroadcast } from '../pages/CreateBroadcast';
import { Analytics } from '../pages/Analytics';
import { Audience } from '../pages/Audience';
import { Templates } from '../pages/Templates';
import { Settings } from '../pages/Settings';
import { Login } from '../pages/Login';
import { ResetPassword } from '../pages/ResetPassword';
import { DeliveryTracking } from '../pages/DeliveryTracking';
import { FeedbackDashboard } from '../pages/FeedbackDashboard';
import { useAuth } from '../hooks/useAuth';
import { RoleProtectedRoute } from '../components/RoleProtectedRoute';
import { Users } from '../pages/admin/Users';
import { Roles } from '../pages/admin/Roles';
import { Organizations } from '../pages/admin/Organizations';

const PrivateRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" replace />;
};

export const AppRoutes = () => {
  return (
    <Routes>
      {/* Auth Routes */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<Login />} />
        <Route path="/reset-password" element={<ResetPassword />} />
      </Route>

      {/* Protected Dashboard Routes */}
      <Route
        element={
          <PrivateRoute>
            <DashboardLayout />
          </PrivateRoute>
        }
      >
        <Route path="/" element={<Navigate to="/login" replace />} />
        
        {/* Specific Dashboards */}
        <Route path="/admin/dashboard" element={
          <RoleProtectedRoute allowedRoles={['ADMIN']}>
            <AdminDashboard />
          </RoleProtectedRoute>
        } />
        
        <Route path="/manager/dashboard" element={
          <RoleProtectedRoute allowedRoles={['MANAGER']}>
            <ManagerDashboard />
          </RoleProtectedRoute>
        } />
        
        <Route path="/member/dashboard" element={
          <RoleProtectedRoute allowedRoles={['CAMPAIGN_PERSON']}>
            <CampaignMemberDashboard />
          </RoleProtectedRoute>
        } />

        <Route path="/campaigns" element={<Campaigns />} />
        <Route path="/create-broadcast" element={<CreateBroadcast />} />
        <Route path="/templates" element={<Templates />} />
        
        <Route path="/delivery-tracking" element={
          <RoleProtectedRoute allowedRoles={['ADMIN', 'MANAGER', 'CAMPAIGN_PERSON']}>
            <DeliveryTracking />
          </RoleProtectedRoute>
        } />
        
        <Route path="/feedback" element={
          <RoleProtectedRoute allowedRoles={['ADMIN', 'MANAGER', 'CAMPAIGN_PERSON']}>
            <FeedbackDashboard />
          </RoleProtectedRoute>
        } />
        
        <Route path="/analytics" element={
          <RoleProtectedRoute allowedRoles={['ADMIN', 'MANAGER', 'CAMPAIGN_PERSON']}>
            <Analytics />
          </RoleProtectedRoute>
        } />
        
        <Route path="/audience" element={<Audience />} />
        
        <Route path="/settings" element={
          <RoleProtectedRoute allowedRoles={['ADMIN']}>
            <Settings />
          </RoleProtectedRoute>
        } />

        {/* Admin Routes */}
        <Route path="/users" element={
          <RoleProtectedRoute allowedRoles={['ADMIN']}>
            <Users />
          </RoleProtectedRoute>
        } />
        <Route path="/roles" element={
          <RoleProtectedRoute allowedRoles={['ADMIN']}>
            <Roles />
          </RoleProtectedRoute>
        } />
        <Route path="/organizations" element={
          <RoleProtectedRoute allowedRoles={['ADMIN']}>
            <Organizations />
          </RoleProtectedRoute>
        } />
        <Route path="/channels" element={
          <RoleProtectedRoute allowedRoles={['ADMIN', 'MANAGER', 'CAMPAIGN_PERSON']}>
            <PlaceholderPage title="Communication Channels" />
          </RoleProtectedRoute>
        } />
        <Route path="/communication-tasks" element={
          <RoleProtectedRoute allowedRoles={['CAMPAIGN_PERSON']}>
            <PlaceholderPage title="Communication Tasks" />
          </RoleProtectedRoute>
        } />

        <Route path="/sentiment" element={
          <RoleProtectedRoute allowedRoles={['ADMIN', 'MANAGER', 'CAMPAIGN_PERSON']}>
            <FeedbackDashboard />
          </RoleProtectedRoute>
        } />
        <Route path="/schedule-campaign" element={
          <RoleProtectedRoute allowedRoles={['MANAGER']}>
            <PlaceholderPage title="Schedule Campaign" />
          </RoleProtectedRoute>
        } />

      </Route>

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
};
