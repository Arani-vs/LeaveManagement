import { useState } from 'react';
import LoginLayout from '../../layouts/LoginLayout';
import LoginForm from '../../components/LoginForm';

const ROLE = 'EMPLOYEE';

function EmployeeLogin() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async () => {
    setError('');
    setIsLoading(true);
    try {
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
        role={ROLE}
        heading="Welcome Back!"
        subtitle="Employee Sign In"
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
        isLoading={isLoading}
        emailPlaceholder="employee@company.com"
      />
    </LoginLayout>
  );
}

export default EmployeeLogin;
