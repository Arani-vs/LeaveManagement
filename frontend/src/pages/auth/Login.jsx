import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import LoginLayout from '../../layouts/LoginLayout';
import LoginForm from '../../components/LoginForm';
import {
  getDashboardPathForRole,
  getStoredUser,
  isAuthenticated,
  login,
} from '../../services/authService';

function Login() {
  const navigate = useNavigate();
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    document.title = 'Staff Leave Management System | Sign In';
    if (isAuthenticated()) {
      const user = getStoredUser();
      navigate(getDashboardPathForRole(user?.role), { replace: true });
    }
  }, [navigate]);

  const handleSubmit = async () => {
    if (isLoading) {
      return;
    }

    setError('');
    setIsLoading(true);
    try {
      const data = await login(identifier, password);
      navigate(getDashboardPathForRole(data.user.role), { replace: true });
    } catch (err) {
      setError(err.message || 'Invalid email/username or password.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleForgotPassword = () => {
    setError('Password reset is not available yet. Please contact your administrator.');
  };

  return (
    <LoginLayout>
      <LoginForm
        heading="Welcome Back!"
        subtitle="Sign in to your SLMS account"
        email={identifier}
        password={password}
        onEmailChange={(e) => {
          setIdentifier(e.target.value);
          if (error) setError('');
        }}
        onPasswordChange={(e) => {
          setPassword(e.target.value);
          if (error) setError('');
        }}
        onSubmit={handleSubmit}
        onForgotPassword={handleForgotPassword}
        error={error}
        isLoading={isLoading}
        emailPlaceholder="name@company.com or username"
      />
    </LoginLayout>
  );
}

export default Login;
