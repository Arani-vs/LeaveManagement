import { Navigate } from 'react-router-dom';
import {
  getDashboardPathForRole,
  getStoredUser,
  isAuthenticated,
} from '../services/authService';

function ProtectedRoute({ allowedRoles, children }) {
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  const user = getStoredUser();
  if (allowedRoles && (!user?.role || !allowedRoles.includes(user.role))) {
    return <Navigate to={getDashboardPathForRole(user?.role)} replace />;
  }

  return children;
}

export default ProtectedRoute;
