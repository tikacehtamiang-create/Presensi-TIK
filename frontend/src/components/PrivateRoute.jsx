import { Navigate } from 'react-router-dom';

const PrivateRoute = ({ children, isAuthenticated, requiredRole = null }) => {
  const userRole = localStorage.getItem('userRole');

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRole && userRole !== requiredRole) {
    // Check if user has higher privileges (super_admin can access admin pages)
    if (requiredRole === 'admin' && userRole === 'super_admin') {
      return children;
    }
    return <Navigate to="/" replace />;
  }

  return children;
};

export default PrivateRoute;