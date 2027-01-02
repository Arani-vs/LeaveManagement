import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { logout } from '../../services/authService';
import { getEmployeeDashboard } from '../../services/dashboardService';
import './EmployeeDashboard.css';

function getInitials(fullName) {
  if (!fullName) return 'EM';
  const parts = fullName.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase();
}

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

function getBalanceCardVariant(name) {
  const lower = (name || '').toLowerCase();
  if (lower.includes('annual')) return 'emp-dash__balance-card--annual';
  if (lower.includes('casual')) return 'emp-dash__balance-card--casual';
  if (lower.includes('sick')) return 'emp-dash__balance-card--sick';
  return 'emp-dash__balance-card--default';
}

function getUsedPercentage(used, allocated) {
  if (!allocated || allocated <= 0) return 0;
  return Math.min(100, Math.round((used / allocated) * 100));
}

function getStatusBadgeClass(statusValue) {
  switch (statusValue) {
    case 'APPROVED':
      return 'emp-dash__badge emp-dash__badge--approved';
    case 'REJECTED':
      return 'emp-dash__badge emp-dash__badge--rejected';
    case 'CANCELLED':
      return 'emp-dash__badge emp-dash__badge--cancelled';
    default:
      return 'emp-dash__badge emp-dash__badge--pending';
  }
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

function IconLogout() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
      <polyline points="16 17 21 12 16 7" />
      <line x1="21" y1="12" x2="9" y2="12" />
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

function IconMenu() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
      <line x1="4" y1="6" x2="20" y2="6" />
      <line x1="4" y1="12" x2="20" y2="12" />
      <line x1="4" y1="18" x2="20" y2="18" />
    </svg>
  );
}

function IconChevron({ open }) {
  return (
    <svg className={`emp-dash__chevron${open ? ' emp-dash__chevron--open' : ''}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <polyline points="6 9 12 15 18 9" />
    </svg>
  );
}

function IconClock() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <polyline points="12 7 12 12 15 15" />
    </svg>
  );
}

function IconCheck() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
      <polyline points="22 4 12 14.01 9 11.01" />
    </svg>
  );
}

function IconX() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <line x1="15" y1="9" x2="9" y2="15" />
      <line x1="9" y1="9" x2="15" y2="15" />
    </svg>
  );
}

function IconFileText() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <line x1="16" y1="13" x2="8" y2="13" />
      <line x1="16" y1="17" x2="8" y2="17" />
    </svg>
  );
}

function IconUser() {
  return (
    <svg className="emp-dash__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" />
    </svg>
  );
}

function EmployeeDashboard() {
  const navigate = useNavigate();
  const currentYear = new Date().getFullYear();
  const yearOptions = [currentYear - 1, currentYear, currentYear + 1];

  const [selectedYear, setSelectedYear] = useState(currentYear);
  const [dashboard, setDashboard] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [profileModalOpen, setProfileModalOpen] = useState(false);

  const profileWrapRef = useRef(null);

  const loadDashboard = useCallback(
    async (year) => {
      setIsLoading(true);
      setError('');
      try {
        const data = await getEmployeeDashboard(year);
        setDashboard(data);
      } catch (err) {
        if (err.status === 401) {
          navigate('/login', { replace: true });
          return;
        }
        setError(err.message || 'Unable to load dashboard data.');
      } finally {
        setIsLoading(false);
      }
    },
    [navigate]
  );

  useEffect(() => {
    document.title = 'Staff Leave Management System | Employee Dashboard';
    loadDashboard(selectedYear);
  }, [selectedYear, loadDashboard]);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (profileWrapRef.current && !profileWrapRef.current.contains(event.target)) {
        setDropdownOpen(false);
      }
    };

    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        setDropdownOpen(false);
        setProfileModalOpen(false);
        setMobileMenuOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, []);

  const handleLogout = () => {
    setDropdownOpen(false);
    logout();
    navigate('/login', { replace: true });
  };

  const handleToggleSidebar = () => {
    if (window.innerWidth <= 820) {
      setMobileMenuOpen((prev) => !prev);
    } else {
      setSidebarCollapsed((prev) => !prev);
    }
  };

  const profile = dashboard?.profile;
  const summary = dashboard?.summary;
  const leaveBalances = dashboard?.leave_balances || [];
  const recentRequests = dashboard?.recent_requests || [];
  const todayLabel = new Date().toLocaleDateString(undefined, {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });

  const shellClass = `emp-dash${sidebarCollapsed ? ' emp-dash--collapsed' : ''}${
    mobileMenuOpen ? ' emp-dash--mobile-open' : ''
  }`;

  return (
    <div className={shellClass}>
      <div
        className="emp-dash__backdrop"
        onClick={() => setMobileMenuOpen(false)}
        aria-hidden="true"
      />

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
          <Link
            to="/employee/dashboard"
            className="emp-dash__nav-link emp-dash__nav-link--active"
            onClick={() => setMobileMenuOpen(false)}
            title="Dashboard"
          >
            <IconGrid />
            <span className="emp-dash__nav-label">Dashboard</span>
          </Link>
          <Link
            to="/leave/apply"
            className="emp-dash__nav-link"
            onClick={() => setMobileMenuOpen(false)}
            title="Apply Leave"
          >
            <IconPlusCalendar />
            <span className="emp-dash__nav-label">Apply Leave</span>
          </Link>
          <Link
            to="/leave/history"
            className="emp-dash__nav-link"
            onClick={() => setMobileMenuOpen(false)}
            title="My Leaves"
          >
            <IconHistory />
            <span className="emp-dash__nav-label">My Leaves</span>
          </Link>
        </nav>

        <div className="emp-dash__sidebar-footer">
          <Link
            to="/settings"
            className="emp-dash__nav-link"
            style={{ marginBottom: '0.5rem' }}
            onClick={() => setMobileMenuOpen(false)}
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
            <button
              type="button"
              className="emp-dash__toggle-btn"
              onClick={handleToggleSidebar}
              aria-label="Toggle navigation sidebar"
              title="Toggle sidebar"
            >
              <IconMenu />
            </button>
            <div className="emp-dash__breadcrumb" aria-label="Breadcrumb">
              <span>SLMS</span>
              <span aria-hidden="true">/</span>
              <span className="emp-dash__breadcrumb-current">
                Employee Dashboard
              </span>
            </div>
          </div>

          <div className="emp-dash__profile-wrap" ref={profileWrapRef}>
            <button
              type="button"
              className="emp-dash__profile-trigger"
              onClick={() => setDropdownOpen((prev) => !prev)}
              aria-haspopup="menu"
              aria-expanded={dropdownOpen}
              aria-label="Open profile menu"
            >
              <span className="emp-dash__avatar" aria-hidden="true">
                {getInitials(profile?.full_name)}
              </span>
              <span className="emp-dash__profile-meta">
                <span className="emp-dash__profile-name">
                  {profile?.full_name || 'Employee'}
                </span>
                <span className="emp-dash__profile-role">
                  {profile?.role || 'EMPLOYEE'}
                </span>
              </span>
              <IconChevron open={dropdownOpen} />
            </button>

            {dropdownOpen && (
              <div className="emp-dash__dropdown" role="menu">
                <div className="emp-dash__dropdown-head">
                  <span className="emp-dash__avatar emp-dash__avatar--lg" aria-hidden="true">
                    {getInitials(profile?.full_name)}
                  </span>
                  <div className="emp-dash__dropdown-identity">
                    <p className="emp-dash__dropdown-name">
                      {profile?.full_name || 'Employee'}
                    </p>
                    <p className="emp-dash__dropdown-code">
                      {profile?.employee_code || '—'} &bull; {profile?.role || 'EMPLOYEE'}
                    </p>
                  </div>
                </div>

                <div className="emp-dash__dropdown-details">
                  <div>
                    <strong>Email:</strong> {profile?.email || '—'}
                  </div>
                  <div>
                    <strong>Department:</strong> {profile?.department || '—'}
                  </div>
                  <div>
                    <strong>Title:</strong> {profile?.job_title || '—'}
                  </div>
                </div>

                <div className="emp-dash__dropdown-actions">
                  <button
                    type="button"
                    role="menuitem"
                    className="emp-dash__dropdown-btn"
                    onClick={() => {
                      setDropdownOpen(false);
                      setProfileModalOpen(true);
                    }}
                  >
                    <IconUser />
                    <span>My Profile</span>
                  </button>
                  <button
                    type="button"
                    role="menuitem"
                    className="emp-dash__dropdown-btn emp-dash__dropdown-btn--danger"
                    onClick={handleLogout}
                  >
                    <IconLogout />
                    <span>Logout</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </header>

        <main className="emp-dash__main">
          <section className="emp-dash__welcome" aria-label="Welcome banner">
            <div>
              <h1 className="emp-dash__greeting">
                {profile ? `Hello, ${profile.full_name}!` : 'Hello!'}
              </h1>
              <p className="emp-dash__welcome-sub">
                {todayLabel} &bull; Viewing leave year {selectedYear}
              </p>
            </div>

            <div className="emp-dash__welcome-controls">
              <div className="emp-dash__year-group">
                <label htmlFor="dashboard-year" className="emp-dash__year-label">
                  Year
                </label>
                <select
                  id="dashboard-year"
                  className="emp-dash__year-select"
                  value={selectedYear}
                  onChange={(e) => setSelectedYear(Number(e.target.value))}
                  disabled={isLoading}
                >
                  {yearOptions.map((year) => (
                    <option key={year} value={year}>
                      {year}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </section>

          {isLoading && (
            <div aria-busy="true" aria-label="Loading dashboard">
              <div className="emp-dash__stats-grid" style={{ marginBottom: '1.5rem' }}>
                <div className="emp-dash__skeleton emp-dash__skeleton--card" />
                <div className="emp-dash__skeleton emp-dash__skeleton--card" />
                <div className="emp-dash__skeleton emp-dash__skeleton--card" />
                <div className="emp-dash__skeleton emp-dash__skeleton--card" />
              </div>
              <div className="emp-dash__card">
                <div className="emp-dash__skeleton emp-dash__skeleton--row" />
                <div className="emp-dash__skeleton emp-dash__skeleton--row" />
                <div className="emp-dash__skeleton emp-dash__skeleton--row" />
              </div>
            </div>
          )}

          {!isLoading && error && (
            <div className="emp-dash__error-box" role="alert">
              <p style={{ margin: '0 0 0.75rem' }}>{error}</p>
              <button
                type="button"
                className="emp-dash__btn-primary"
                onClick={() => loadDashboard(selectedYear)}
              >
                Try Again
              </button>
            </div>
          )}

          {!isLoading && !error && dashboard && (
            <>
              <section aria-labelledby="summary-heading">
                <h2 id="summary-heading" className="emp-dash__section-title">
                  Leave Summary
                </h2>
                <div className="emp-dash__stats-grid">
                  <article className="emp-dash__stat-card">
                    <div>
                      <span className="emp-dash__stat-label">Pending Requests</span>
                      <span className="emp-dash__stat-value">{summary.pending_requests}</span>
                    </div>
                    <span className="emp-dash__stat-icon emp-dash__stat-icon--pending">
                      <IconClock />
                    </span>
                  </article>

                  <article className="emp-dash__stat-card">
                    <div>
                      <span className="emp-dash__stat-label">Approved Requests</span>
                      <span className="emp-dash__stat-value">{summary.approved_requests}</span>
                    </div>
                    <span className="emp-dash__stat-icon emp-dash__stat-icon--approved">
                      <IconCheck />
                    </span>
                  </article>

                  <article className="emp-dash__stat-card">
                    <div>
                      <span className="emp-dash__stat-label">Rejected Requests</span>
                      <span className="emp-dash__stat-value">{summary.rejected_requests}</span>
                    </div>
                    <span className="emp-dash__stat-icon emp-dash__stat-icon--rejected">
                      <IconX />
                    </span>
                  </article>

                  <article className="emp-dash__stat-card">
                    <div>
                      <span className="emp-dash__stat-label">Total Requests</span>
                      <span className="emp-dash__stat-value">{summary.total_requests}</span>
                    </div>
                    <span className="emp-dash__stat-icon emp-dash__stat-icon--total">
                      <IconFileText />
                    </span>
                  </article>
                </div>
              </section>

              <section aria-labelledby="balances-heading">
                <h2 id="balances-heading" className="emp-dash__section-title">
                  Yearly Leave Balances ({dashboard.year})
                </h2>
                {leaveBalances.length === 0 ? (
                  <div className="emp-dash__card">
                    <p className="emp-dash__empty">
                      No leave balances have been allocated for {dashboard.year}.
                    </p>
                  </div>
                ) : (
                  <div className="emp-dash__balance-grid">
                    {leaveBalances.map((balance) => {
                      const usedPct = getUsedPercentage(
                        balance.used_days,
                        balance.allocated_days
                      );
                      return (
                        <article
                          key={balance.leave_type_id}
                          className={`emp-dash__balance-card ${getBalanceCardVariant(
                            balance.leave_type_name
                          )}`}
                        >
                          <div className="emp-dash__balance-top">
                            <h3 className="emp-dash__balance-name">
                              {balance.leave_type_name}
                            </h3>
                            <span className="emp-dash__balance-pct">
                              {usedPct}% used
                            </span>
                          </div>
                          <div>
                            <p className="emp-dash__balance-remaining">
                              {balance.remaining_days}
                            </p>
                            <span className="emp-dash__balance-caption">
                              days remaining
                            </span>
                          </div>
                          <div
                            className="emp-dash__progress"
                            role="progressbar"
                            aria-valuenow={usedPct}
                            aria-valuemin={0}
                            aria-valuemax={100}
                            aria-label={`${balance.leave_type_name} used percentage`}
                          >
                            <div
                              className="emp-dash__progress-fill"
                              style={{ width: `${usedPct}%` }}
                            />
                          </div>
                          <div className="emp-dash__balance-breakdown">
                            <span>Allocated: {balance.allocated_days}</span>
                            <span>Used: {balance.used_days}</span>
                          </div>
                        </article>
                      );
                    })}
                  </div>
                )}
              </section>

              <section className="emp-dash__card" aria-labelledby="quick-actions-heading">
                <h2
                  id="quick-actions-heading"
                  className="emp-dash__section-title"
                  style={{ marginBottom: '0.75rem' }}
                >
                  Quick Actions
                </h2>
                <div className="emp-dash__quick-actions">
                  <Link to="/leave/apply" className="emp-dash__btn-primary">
                    <IconPlusCalendar />
                    <span>Apply for Leave</span>
                  </Link>
                  <Link to="/leave/history" className="emp-dash__btn-secondary">
                    <IconHistory />
                    <span>View Leave History</span>
                  </Link>
                </div>
              </section>

              <section className="emp-dash__card" aria-labelledby="recent-heading">
                <div className="emp-dash__card-header">
                  <h2
                    id="recent-heading"
                    className="emp-dash__section-title"
                    style={{ margin: 0 }}
                  >
                    Recent Leave Requests
                  </h2>
                  <Link to="/leave/history" className="emp-dash__link">
                    View All &rarr;
                  </Link>
                </div>

                {recentRequests.length === 0 ? (
                  <p className="emp-dash__empty">
                    You have not submitted any leave requests yet.
                  </p>
                ) : (
                  <div className="emp-dash__table-wrap">
                    <table className="emp-dash__table">
                      <thead>
                        <tr>
                          <th>Request ID</th>
                          <th>Leave Type</th>
                          <th>Start Date</th>
                          <th>End Date</th>
                          <th>Working Days</th>
                          <th>Status</th>
                          <th>Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        {recentRequests.map((req) => (
                          <tr key={req.id}>
                            <td>#{req.id}</td>
                            <td>{req.leave_type_name}</td>
                            <td>{formatDate(req.start_date)}</td>
                            <td>{formatDate(req.end_date)}</td>
                            <td>{req.total_days}</td>
                            <td>
                              <span className={getStatusBadgeClass(req.status)}>
                                {req.status}
                              </span>
                            </td>
                            <td>
                              <Link to="/leave/history" className="emp-dash__link">
                                Details
                              </Link>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            </>
          )}
        </main>
      </div>

      {profileModalOpen && profile && (
        <div
          className="emp-dash__modal-backdrop"
          onClick={() => setProfileModalOpen(false)}
          role="dialog"
          aria-modal="true"
          aria-labelledby="profile-modal-title"
        >
          <div className="emp-dash__modal" onClick={(e) => e.stopPropagation()}>
            <div className="emp-dash__modal-header">
              <h2 id="profile-modal-title" className="emp-dash__modal-title">
                My Profile
              </h2>
              <button
                type="button"
                className="emp-dash__modal-close"
                onClick={() => setProfileModalOpen(false)}
                aria-label="Close profile modal"
              >
                &times;
              </button>
            </div>

            <div className="emp-dash__modal-hero">
              <span className="emp-dash__avatar emp-dash__avatar--lg" aria-hidden="true">
                {getInitials(profile.full_name)}
              </span>
              <div>
                <p className="emp-dash__dropdown-name">{profile.full_name}</p>
                <p className="emp-dash__dropdown-code">
                  {profile.employee_code} &bull; {profile.role}
                </p>
              </div>
            </div>

            <dl className="emp-dash__modal-list">
              <div>
                <dt>Employee Code</dt>
                <dd>{profile.employee_code}</dd>
              </div>
              <div>
                <dt>Email Address</dt>
                <dd>{profile.email}</dd>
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
                <dt>Assigned Manager</dt>
                <dd>{profile.manager_name || '—'}</dd>
              </div>
              <div>
                <dt>Date Joined</dt>
                <dd>{formatDate(profile.date_joined)}</dd>
              </div>
            </dl>
          </div>
        </div>
      )}
    </div>
  );
}

export default EmployeeDashboard;
