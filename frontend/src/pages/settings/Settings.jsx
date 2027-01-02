import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  changePassword,
  getCurrentUser,
  logout,
  updateProfile,
} from '../../services/authService';
import '../dashboard/EmployeeDashboard.css';
import './Settings.css';

function formatDate(value) {
  if (!value) return '—';
  const parsed = new Date(`${value}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

function getPasswordStrength(password) {
  const checks = [
    { label: 'At least 8 characters', met: password.length >= 8 },
    { label: 'Contains an uppercase letter', met: /[A-Z]/.test(password) },
    { label: 'Contains a lowercase letter', met: /[a-z]/.test(password) },
    { label: 'Contains a number', met: /\d/.test(password) },
    { label: 'Contains a special character', met: /[^A-Za-z0-9]/.test(password) },
  ];
  const score = checks.filter((c) => c.met).length;
  let level = 'weak';
  let label = 'Weak';
  if (score >= 4) {
    level = 'strong';
    label = 'Strong';
  } else if (score >= 3) {
    level = 'medium';
    label = 'Medium';
  }
  return { checks, score, pct: (score / checks.length) * 100, level, label };
}

function IconGrid() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="3" y="3" width="7" height="7" rx="1" />
      <rect x="14" y="3" width="7" height="7" rx="1" />
      <rect x="3" y="14" width="7" height="7" rx="1" />
      <rect x="14" y="14" width="7" height="7" rx="1" />
    </svg>
  );
}

function IconPlusCalendar() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="3" y="4" width="18" height="18" rx="2" />
      <line x1="16" y1="2" x2="16" y2="6" />
      <line x1="8" y1="2" x2="8" y2="6" />
      <line x1="3" y1="10" x2="21" y2="10" />
      <line x1="12" y1="14" x2="12" y2="18" />
      <line x1="10" y1="16" x2="14" y2="16" />
    </svg>
  );
}

function IconHistory() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <polyline points="12 7 12 12 15 14" />
    </svg>
  );
}

function IconSettings() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="3" />
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.604.852.997 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
    </svg>
  );
}

function IconLogout() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
      <polyline points="16 17 21 12 16 7" />
      <line x1="21" y1="12" x2="9" y2="12" />
    </svg>
  );
}

function Settings() {
  const navigate = useNavigate();

  const [profile, setProfile] = useState(null);
  const [loadingProfile, setLoadingProfile] = useState(true);
  const [profileLoadError, setProfileLoadError] = useState('');

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [savingProfile, setSavingProfile] = useState(false);
  const [profileError, setProfileError] = useState('');
  const [profileSuccess, setProfileSuccess] = useState('');

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showCurrent, setShowCurrent] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [savingPassword, setSavingPassword] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [passwordSuccess, setPasswordSuccess] = useState('');

  useEffect(() => {
    document.title = 'Staff Leave Management System | Settings';
    let mounted = true;

    async function loadProfile() {
      setLoadingProfile(true);
      setProfileLoadError('');
      try {
        const data = await getCurrentUser();
        if (!mounted) return;
        if (!data) {
          navigate('/login', { replace: true });
          return;
        }
        setProfile(data);
        setFullName(data.full_name || '');
        setEmail(data.email || '');
      } catch (err) {
        if (!mounted) return;
        setProfileLoadError(err.message || 'Unable to load your profile.');
      } finally {
        if (mounted) setLoadingProfile(false);
      }
    }

    loadProfile();
    return () => {
      mounted = false;
    };
  }, [navigate]);

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const handleProfileSubmit = async (event) => {
    event.preventDefault();
    if (savingProfile) return;

    setProfileError('');
    setProfileSuccess('');

    if (!fullName.trim()) {
      setProfileError('Full name cannot be empty.');
      return;
    }
    if (!email.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setProfileError('Please enter a valid email address.');
      return;
    }

    setSavingProfile(true);
    try {
      const updated = await updateProfile({ full_name: fullName, email });
      setProfile(updated);
      setFullName(updated.full_name || '');
      setEmail(updated.email || '');
      setProfileSuccess('Your profile has been updated successfully.');
    } catch (err) {
      if (err.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      setProfileError(err.message || 'Failed to update profile.');
    } finally {
      setSavingProfile(false);
    }
  };

  const handleCancelProfile = () => {
    setProfileError('');
    setProfileSuccess('');
    setFullName(profile?.full_name || '');
    setEmail(profile?.email || '');
  };

  const handlePasswordSubmit = async (event) => {
    event.preventDefault();
    if (savingPassword) return;

    setPasswordError('');
    setPasswordSuccess('');

    if (!currentPassword || !newPassword || !confirmPassword) {
      setPasswordError('Please fill in all password fields.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setPasswordError('New password and confirmation do not match.');
      return;
    }

    setSavingPassword(true);
    try {
      await changePassword({
        current_password: currentPassword,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });
      setPasswordSuccess('Password changed successfully. Redirecting to sign in...');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      logout();
      navigate('/login', { replace: true });
    } catch (err) {
      if (err.status === 401) {
        navigate('/login', { replace: true });
        return;
      }
      setPasswordError(err.message || 'Failed to update password.');
    } finally {
      setSavingPassword(false);
    }
  };

  const strength = getPasswordStrength(newPassword);

  return (
    <div className="emp-dash">
      <aside className="emp-dash__sidebar" aria-label="Sidebar navigation">
        <div className="emp-dash__brand">
          <span className="emp-dash__brand-mark" aria-hidden="true">
            SLMS
          </span>
          <div className="emp-dash__brand-text">
            <p className="emp-dash__brand-title">SLMS</p>
            <p className="emp-dash__brand-sub">Staff Leave Management</p>
          </div>
        </div>

        <nav className="emp-dash__nav" aria-label="Employee menu">
          <Link to="/employee/dashboard" className="emp-dash__nav-link" title="Dashboard">
            <IconGrid />
            <span className="emp-dash__nav-label">Dashboard</span>
          </Link>
          <Link to="/leave/apply" className="emp-dash__nav-link" title="Apply Leave">
            <IconPlusCalendar />
            <span className="emp-dash__nav-label">Apply Leave</span>
          </Link>
          <Link to="/leave/history" className="emp-dash__nav-link" title="My Leaves">
            <IconHistory />
            <span className="emp-dash__nav-label">My Leaves</span>
          </Link>
        </nav>

        <div className="emp-dash__sidebar-footer">
          <Link
            to="/settings"
            className="emp-dash__nav-link emp-dash__nav-link--active"
            style={{ marginBottom: '0.5rem' }}
            title="Settings"
          >
            <IconSettings />
            <span className="emp-dash__nav-label">Settings</span>
          </Link>
          <button
            type="button"
            className="emp-dash__logout-btn"
            onClick={handleLogout}
            title="Logout"
          >
            <IconLogout />
            <span className="emp-dash__nav-label">Logout</span>
          </button>
        </div>
      </aside>

      <div className="emp-dash__shell">
        <header className="emp-dash__topbar">
          <div className="emp-dash__topbar-left">
            <div className="emp-dash__breadcrumb" aria-label="Breadcrumb">
              <Link to="/employee/dashboard" className="emp-dash__link">
                Dashboard
              </Link>
              <span aria-hidden="true">/</span>
              <span className="emp-dash__breadcrumb-current">Settings</span>
            </div>
          </div>
        </header>

        <main className="emp-dash__main">
          <div>
            <h1 className="emp-dash__greeting">Account Settings</h1>
            <p className="emp-dash__welcome-sub">
              Manage your personal profile details and account security
            </p>
          </div>

          {loadingProfile && (
            <div className="settings-card" role="status">
              Loading your profile information...
            </div>
          )}

          {!loadingProfile && profileLoadError && (
            <div className="emp-dash__error-box" role="alert">
              {profileLoadError}
            </div>
          )}

          {!loadingProfile && !profileLoadError && profile && (
            <div className="settings-grid">
              <section className="settings-card" aria-labelledby="profile-settings-title">
                <header className="settings-card__header">
                  <h2 id="profile-settings-title" className="settings-card__title">
                    Profile Settings
                  </h2>
                  <p className="settings-card__subtitle">
                    Update your full name and email address. Other fields are managed by HR.
                  </p>
                </header>

                <form className="settings-form" onSubmit={handleProfileSubmit} noValidate>
                  {profileError && (
                    <div className="settings-alert settings-alert--error" role="alert">
                      {profileError}
                    </div>
                  )}
                  {profileSuccess && (
                    <div className="settings-alert settings-alert--success" role="status">
                      {profileSuccess}
                    </div>
                  )}

                  <div className="settings-field">
                    <label htmlFor="settings-full-name" className="settings-label">
                      Full Name
                    </label>
                    <input
                      id="settings-full-name"
                      type="text"
                      className="settings-input"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      disabled={savingProfile}
                      required
                    />
                  </div>

                  <div className="settings-field">
                    <label htmlFor="settings-email" className="settings-label">
                      Email Address
                    </label>
                    <input
                      id="settings-email"
                      type="email"
                      className="settings-input"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      disabled={savingProfile}
                      required
                    />
                  </div>

                  <div className="settings-actions">
                    <button
                      type="submit"
                      className="emp-dash__btn-primary"
                      disabled={savingProfile}
                    >
                      {savingProfile ? 'Saving...' : 'Save Changes'}
                    </button>
                    <button
                      type="button"
                      className="emp-dash__btn-secondary"
                      onClick={handleCancelProfile}
                      disabled={savingProfile}
                    >
                      Cancel
                    </button>
                  </div>
                </form>

                <dl className="settings-readonly-grid">
                  <div>
                    <dt>Employee Code</dt>
                    <dd>{profile.employee_code}</dd>
                  </div>
                  <div>
                    <dt>Department</dt>
                    <dd>{profile.department}</dd>
                  </div>
                  <div>
                    <dt>Job Title</dt>
                    <dd>{profile.job_title || '—'}</dd>
                  </div>
                  <div>
                    <dt>Role</dt>
                    <dd>{profile.role}</dd>
                  </div>
                  <div>
                    <dt>Manager ID</dt>
                    <dd>{profile.manager ?? '—'}</dd>
                  </div>
                  <div>
                    <dt>Date Joined</dt>
                    <dd>{formatDate(profile.date_joined)}</dd>
                  </div>
                  <div>
                    <dt>Account Status</dt>
                    <dd>{profile.is_active ? 'Active' : 'Inactive'}</dd>
                  </div>
                </dl>
              </section>

              <section className="settings-card" aria-labelledby="security-settings-title">
                <header className="settings-card__header">
                  <h2 id="security-settings-title" className="settings-card__title">
                    Security Settings
                  </h2>
                  <p className="settings-card__subtitle">
                    Change your password. You will be signed out after updating.
                  </p>
                </header>

                <form className="settings-form" onSubmit={handlePasswordSubmit} noValidate>
                  {passwordError && (
                    <div className="settings-alert settings-alert--error" role="alert">
                      {passwordError}
                    </div>
                  )}
                  {passwordSuccess && (
                    <div className="settings-alert settings-alert--success" role="status">
                      {passwordSuccess}
                    </div>
                  )}

                  <div className="settings-field">
                    <label htmlFor="current-password" className="settings-label">
                      Current Password
                    </label>
                    <div className="settings-input-wrap">
                      <input
                        id="current-password"
                        type={showCurrent ? 'text' : 'password'}
                        className="settings-input settings-input--password"
                        value={currentPassword}
                        onChange={(e) => setCurrentPassword(e.target.value)}
                        autoComplete="current-password"
                        disabled={savingPassword}
                        required
                      />
                      <button
                        type="button"
                        className="settings-toggle-btn"
                        onClick={() => setShowCurrent((prev) => !prev)}
                        aria-label={showCurrent ? 'Hide current password' : 'Show current password'}
                      >
                        {showCurrent ? 'Hide' : 'Show'}
                      </button>
                    </div>
                  </div>

                  <div className="settings-field">
                    <label htmlFor="new-password" className="settings-label">
                      New Password
                    </label>
                    <div className="settings-input-wrap">
                      <input
                        id="new-password"
                        type={showNew ? 'text' : 'password'}
                        className="settings-input settings-input--password"
                        value={newPassword}
                        onChange={(e) => setNewPassword(e.target.value)}
                        autoComplete="new-password"
                        disabled={savingPassword}
                        required
                      />
                      <button
                        type="button"
                        className="settings-toggle-btn"
                        onClick={() => setShowNew((prev) => !prev)}
                        aria-label={showNew ? 'Hide new password' : 'Show new password'}
                      >
                        {showNew ? 'Hide' : 'Show'}
                      </button>
                    </div>
                  </div>

                  {newPassword && (
                    <div className="settings-strength">
                      <div className="settings-strength__bar">
                        <div
                          className={`settings-strength__fill settings-strength__fill--${strength.level}`}
                          style={{ width: `${strength.pct}%` }}
                        />
                      </div>
                      <span className="settings-strength__label">
                        Strength: {strength.label}
                      </span>
                      <ul className="settings-checklist">
                        {strength.checks.map((item) => (
                          <li
                            key={item.label}
                            className={item.met ? 'settings-checklist__item--met' : undefined}
                          >
                            {item.met ? '✓ ' : '○ '}
                            {item.label}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="settings-field">
                    <label htmlFor="confirm-password" className="settings-label">
                      Confirm New Password
                    </label>
                    <div className="settings-input-wrap">
                      <input
                        id="confirm-password"
                        type={showConfirm ? 'text' : 'password'}
                        className="settings-input settings-input--password"
                        value={confirmPassword}
                        onChange={(e) => setConfirmPassword(e.target.value)}
                        autoComplete="new-password"
                        disabled={savingPassword}
                        required
                      />
                      <button
                        type="button"
                        className="settings-toggle-btn"
                        onClick={() => setShowConfirm((prev) => !prev)}
                        aria-label={showConfirm ? 'Hide confirm password' : 'Show confirm password'}
                      >
                        {showConfirm ? 'Hide' : 'Show'}
                      </button>
                    </div>
                  </div>

                  <div className="settings-actions">
                    <button
                      type="submit"
                      className="emp-dash__btn-primary"
                      disabled={savingPassword}
                    >
                      {savingPassword ? 'Updating...' : 'Update Password'}
                    </button>
                  </div>
                </form>
              </section>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default Settings;
