import { useState } from 'react';
import LoginLayout from '../../layouts/LoginLayout';
import LoginForm from '../../components/LoginForm';

const ROLE = 'ADMIN';

function AdminLogin() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = () => {
    if (!email.trim() || !password) {
      setError('Please enter both your email and password.');
      return;
    }

    setError('Authentication API is not connected yet.');
  };

  const handleForgotPassword = () => {
    setError('Password reset is not available yet. Please contact your administrator.');
  };

  return (
    <LoginLayout>
      <LoginForm
        role={ROLE}
        heading="Welcome Back!"
        subtitle="Admin Sign In"
        email={email}
        password={password}
        onEmailChange={(e) => {
          setEmail(e.target.value);
          if (error) setError('');
        }}
        onPasswordChange={(e) => {
          setPassword(e.target.value);
          if (error) setError('');
        }}
        onSubmit={handleSubmit}
        onForgotPassword={handleForgotPassword}
        error={error}
        emailPlaceholder="admin@company.com"
      />
    </LoginLayout>
  );
}

export default AdminLogin;
