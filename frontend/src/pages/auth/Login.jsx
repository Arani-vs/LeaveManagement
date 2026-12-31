import { useEffect, useState } from 'react';
import LoginLayout from '../../layouts/LoginLayout';
import LoginForm from '../../components/LoginForm';

// Expected role -> dashboard mapping for backend auth integration:
// EMPLOYEE -> /employee/dashboard, MANAGER -> /manager/dashboard, ADMIN -> /admin/dashboard

function Login() {
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    document.title = 'Staff Leave Management System | Sign In';
  }, []);

  const handleSubmit = async () => {
    setError('');
    setIsLoading(true);
    try {
      // Backend Django authentication API is not implemented yet.
      await new Promise((resolve) => setTimeout(resolve, 350));
      setError('Authentication API is not connected yet.');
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
