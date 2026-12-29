import { useId, useState } from 'react';
import './LoginForm.css';

function LoginForm({
  heading = 'Sign In',
  subtitle = 'Enter your credentials to continue',
  email = '',
  password = '',
  onEmailChange,
  onPasswordChange,
  onSubmit,
  onForgotPassword,
  error = '',
  isLoading = false,
  submitLabel = 'Sign In',
  emailPlaceholder = 'name@company.com',
  passwordPlaceholder = 'Enter your password',
}) {
  const [showPassword, setShowPassword] = useState(false);
  const emailId = useId();
  const passwordId = useId();

  const handleSubmit = (event) => {
    event.preventDefault();
    if (onSubmit) {
      onSubmit(event);
    }
  };

  return (
    <form className="login-form" onSubmit={handleSubmit} noValidate>
      <div className="login-form__header">
        <h2 className="login-form__heading">{heading}</h2>
        {subtitle && <p className="login-form__subtitle">{subtitle}</p>}
      </div>

      {error && (
        <div className="login-form__error" role="alert">
          {error}
        </div>
      )}

      <div className="login-form__field">
        <label className="login-form__label" htmlFor={emailId}>
          Email
        </label>
        <input
          id={emailId}
          name="email"
          type="email"
          className="login-form__input"
          value={email}
          onChange={onEmailChange}
          placeholder={emailPlaceholder}
          autoComplete="email"
          disabled={isLoading}
          required
        />
      </div>

      <div className="login-form__field">
        <label className="login-form__label" htmlFor={passwordId}>
          Password
        </label>
        <div className="login-form__input-wrap">
          <input
            id={passwordId}
            name="password"
            type={showPassword ? 'text' : 'password'}
            className="login-form__input login-form__input--password"
            value={password}
            onChange={onPasswordChange}
            placeholder={passwordPlaceholder}
            autoComplete="current-password"
            disabled={isLoading}
            required
          />
          <button
            type="button"
            className="login-form__toggle-btn"
            onClick={() => setShowPassword((prev) => !prev)}
            aria-label={showPassword ? 'Hide password' : 'Show password'}
            aria-pressed={showPassword}
            disabled={isLoading}
          >
            {showPassword ? 'Hide' : 'Show'}
          </button>
        </div>
      </div>

      <div className="login-form__actions-row">
        <button
          type="button"
          className="login-form__forgot-link"
          onClick={onForgotPassword}
          disabled={isLoading}
        >
          Forgot Password?
        </button>
      </div>

      <button
        type="submit"
        className="login-form__submit-btn"
        disabled={isLoading}
      >
        {isLoading ? 'Signing in...' : submitLabel}
      </button>
    </form>
  );
}

export default LoginForm;
