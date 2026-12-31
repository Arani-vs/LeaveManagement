import { useId, useRef, useState } from 'react';
import './LoginForm.css';

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validateIdentifier(value) {
  const trimmed = value.trim();
  if (!trimmed) {
    return 'Email or username is required.';
  }
  if (trimmed.includes('@') && !EMAIL_PATTERN.test(trimmed)) {
    return 'Please enter a valid email address.';
  }
  return '';
}

function validatePassword(value) {
  if (!value) {
    return 'Password is required.';
  }
  return '';
}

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
  emailPlaceholder = 'name@company.com or username',
  passwordPlaceholder = 'Enter your password',
}) {
  const [showPassword, setShowPassword] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({ email: '', password: '' });
  const [internalSubmitting, setInternalSubmitting] = useState(false);

  const submittingRef = useRef(false);
  const emailInputRef = useRef(null);
  const passwordInputRef = useRef(null);

  const emailId = useId();
  const passwordId = useId();
  const emailErrorId = useId();
  const passwordErrorId = useId();

  const busy = isLoading || internalSubmitting;

  const handleEmailChange = (event) => {
    const nextValue = event.target.value;
    if (fieldErrors.email) {
      setFieldErrors((prev) => ({
        ...prev,
        email: validateIdentifier(nextValue),
      }));
    }
    if (onEmailChange) {
      onEmailChange(event);
    }
  };

  const handlePasswordChange = (event) => {
    const nextValue = event.target.value;
    if (fieldErrors.password) {
      setFieldErrors((prev) => ({
        ...prev,
        password: validatePassword(nextValue),
      }));
    }
    if (onPasswordChange) {
      onPasswordChange(event);
    }
  };

  const handleEmailBlur = () => {
    if (email) {
      setFieldErrors((prev) => ({
        ...prev,
        email: validateIdentifier(email),
      }));
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (busy || submittingRef.current) {
      return;
    }

    const emailError = validateIdentifier(email);
    const passwordError = validatePassword(password);

    if (emailError || passwordError) {
      setFieldErrors({ email: emailError, password: passwordError });
      if (emailError) {
        emailInputRef.current?.focus();
      } else {
        passwordInputRef.current?.focus();
      }
      return;
    }

    setFieldErrors({ email: '', password: '' });

    if (!onSubmit) {
      return;
    }

    submittingRef.current = true;
    setInternalSubmitting(true);
    try {
      await onSubmit(event);
    } finally {
      submittingRef.current = false;
      setInternalSubmitting(false);
    }
  };

  return (
    <form
      className="login-form"
      onSubmit={handleSubmit}
      aria-busy={busy}
      noValidate
    >
      <div className="login-form__header">
        <h2 className="login-form__heading">{heading}</h2>
        {subtitle && <p className="login-form__subtitle">{subtitle}</p>}
      </div>

      {error && (
        <div
          className="login-form__error"
          role="alert"
          aria-live="assertive"
        >
          {error}
        </div>
      )}

      <div className="login-form__field">
        <label className="login-form__label" htmlFor={emailId}>
          Email or Username
        </label>
        <input
          ref={emailInputRef}
          id={emailId}
          name="email"
          type="text"
          className={`login-form__input${fieldErrors.email ? ' login-form__input--error' : ''}`}
          value={email}
          onChange={handleEmailChange}
          onBlur={handleEmailBlur}
          placeholder={emailPlaceholder}
          autoComplete="username"
          aria-invalid={Boolean(fieldErrors.email)}
          aria-describedby={fieldErrors.email ? emailErrorId : undefined}
          disabled={busy}
          required
        />
        {fieldErrors.email && (
          <p id={emailErrorId} className="login-form__field-error" role="alert">
            {fieldErrors.email}
          </p>
        )}
      </div>

      <div className="login-form__field">
        <label className="login-form__label" htmlFor={passwordId}>
          Password
        </label>
        <div className="login-form__input-wrap">
          <input
            ref={passwordInputRef}
            id={passwordId}
            name="password"
            type={showPassword ? 'text' : 'password'}
            className={`login-form__input login-form__input--password${fieldErrors.password ? ' login-form__input--error' : ''}`}
            value={password}
            onChange={handlePasswordChange}
            placeholder={passwordPlaceholder}
            autoComplete="current-password"
            aria-invalid={Boolean(fieldErrors.password)}
            aria-describedby={fieldErrors.password ? passwordErrorId : undefined}
            disabled={busy}
            required
          />
          <button
            type="button"
            className="login-form__toggle-btn"
            onClick={() => setShowPassword((prev) => !prev)}
            aria-label={showPassword ? 'Hide password' : 'Show password'}
            aria-pressed={showPassword}
            disabled={busy}
          >
            {showPassword ? 'Hide' : 'Show'}
          </button>
        </div>
        {fieldErrors.password && (
          <p id={passwordErrorId} className="login-form__field-error" role="alert">
            {fieldErrors.password}
          </p>
        )}
      </div>

      <div className="login-form__actions-row">
        <button
          type="button"
          className="login-form__forgot-link"
          onClick={onForgotPassword}
          disabled={busy}
        >
          Forgot Password?
        </button>
      </div>

      <button
        type="submit"
        className="login-form__submit-btn"
        disabled={busy}
      >
        {busy ? 'Signing in...' : submitLabel}
      </button>
    </form>
  );
}

export default LoginForm;
