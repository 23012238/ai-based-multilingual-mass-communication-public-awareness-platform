import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export const RoleProtectedRoute = ({ allowedRoles, children }) => {
  const { user, isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  // Admin gets access to everything
  if (user?.role === 'ADMIN') {
    return children;
  }

  if (!allowedRoles.includes(user?.role)) {
    // If they shouldn't be here, redirect to their main dashboard.
    if (user?.role === 'MANAGER') {
      return <Navigate to="/manager/dashboard" replace />;
    } else if (user?.role === 'CAMPAIGN_PERSON') {
      return <Navigate to="/communication/dashboard" replace />;
    }
    return <Navigate to="/admin/dashboard" replace />;
  }

  return children;
};
