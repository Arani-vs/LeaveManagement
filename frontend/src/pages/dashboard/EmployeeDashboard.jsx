import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { logout } from '../../services/authService';
import { getEmployeeDashboard } from '../../services/dashboardService';
import './EmployeeDashboard.css';

function formatDate(value) {
  if (!value) return '—';
  const parsed = new Date(`${value}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

function getBalanceCardVariant(leaveTypeName) {
  const normalized = (leaveTypeName || '').toLowerCase();
  if (normalized.includes('annual')) return 'emp-dashboard__balance-card--annual';
  if (normalized.includes('casual')) return 'emp-dashboard__balance-card--casual';
  if (normalized.includes('sick')) return 'emp-dashboard__balance-card--sick';
  return 'emp-dashboard__balance-card--default';
}

function getStatusBadgeClass(statusValue) {
  switch (statusValue) {
    case 'APPROVED':
      return 'emp-dashboard__badge emp-dashboard__badge--approved';
    case 'REJECTED':
      return 'emp-dashboard__badge emp-dashboard__badge--rejected';
    case 'CANCELLED':
      return 'emp-dashboard__badge emp-dashboard__badge--cancelled';
    default:
      return 'emp-dashboard__badge emp-dashboard__badge--pending';
  }
}

function EmployeeDashboard() {
  const navigate = useNavigate();
  const currentYear = new Date().getFullYear();
  const yearOptions = [currentYear - 1, currentYear, currentYear + 1];

  const [selectedYear, setSelectedYear] = useState(currentYear);
  const [dashboard, setDashboard] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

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

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const profile = dashboard?.profile;
  const summary = dashboard?.summary;
  const leaveBalances = dashboard?.leave_balances || [];
  const recentRequests = dashboard?.recent_requests || [];

  return (
    <div className="emp-dashboard">
      <aside className="emp-dashboard__sidebar">
        <div className="emp-dashboard__brand">
          <span className="emp-dashboard__brand-mark" aria-hidden="true">
            SLMS
          </span>
          <div>
            <p className="emp-dashboard__brand-title">SLMS Portal</p>
            <p className="emp-dashboard__brand-sub">Employee Workspace</p>
          </div>
        </div>

        <nav className="emp-dashboard__nav" aria-label="Employee navigation">
          <Link
            to="/employee/dashboard"
            className="emp-dashboard__nav-link emp-dashboard__nav-link--active"
          >
            Dashboard
          </Link>
          <Link to="/leave/apply" className="emp-dashboard__nav-link">
            Apply Leave
          </Link>
          <Link to="/leave/history" className="emp-dashboard__nav-link">
            Leave History
          </Link>
        </nav>

        <div className="emp-dashboard__sidebar-footer">
          <button
            type="button"
            className="emp-dashboard__logout-btn"
            onClick={handleLogout}
          >
            Logout
          </button>
        </div>
      </aside>

      <main className="emp-dashboard__main">
        <header className="emp-dashboard__header">
          <div>
            <h1 className="emp-dashboard__welcome">
              {profile ? `Welcome, ${profile.full_name}` : 'Employee Dashboard'}
            </h1>
            {profile ? (
              <p className="emp-dashboard__meta">
                {profile.employee_code} &bull; {profile.department}
                {profile.job_title ? ` &bull; ${profile.job_title}` : ''}
                {profile.manager_name ? ` &bull; Manager: ${profile.manager_name}` : ''}
              </p>
            ) : (
              <p className="emp-dashboard__meta">
                Overview of your yearly leave balances and recent requests
              </p>
            )}
          </div>

          <div className="emp-dashboard__controls">
            <div className="emp-dashboard__year-group">
              <label
                htmlFor="dashboard-year"
                className="emp-dashboard__year-label"
              >
                Year
              </label>
              <select
                id="dashboard-year"
                className="emp-dashboard__year-select"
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
            <Link to="/leave/apply" className="emp-dashboard__primary-btn">
              + Apply Leave
            </Link>
          </div>
        </header>

        {isLoading && (
          <div className="emp-dashboard__state" role="status" aria-live="polite">
            Loading your dashboard data...
          </div>
        )}

        {!isLoading && error && (
          <div className="emp-dashboard__state emp-dashboard__state--error" role="alert">
            <p style={{ margin: 0 }}>{error}</p>
            <button
              type="button"
              className="emp-dashboard__retry-btn"
              onClick={() => loadDashboard(selectedYear)}
            >
              Try Again
            </button>
          </div>
        )}

        {!isLoading && !error && dashboard && (
          <>
            <section aria-labelledby="request-summary-heading">
              <h2 id="request-summary-heading" className="emp-dashboard__section-title">
                Leave Request Summary
              </h2>
              <div className="emp-dashboard__stats-grid">
                <article className="emp-dashboard__stat-card emp-dashboard__stat-card--total">
                  <span className="emp-dashboard__stat-label">Total Requests</span>
                  <span className="emp-dashboard__stat-value">{summary.total_requests}</span>
                  <span className="emp-dashboard__stat-sub">All leave requests</span>
                </article>
                <article className="emp-dashboard__stat-card emp-dashboard__stat-card--pending">
                  <span className="emp-dashboard__stat-label">Pending</span>
                  <span className="emp-dashboard__stat-value">{summary.pending_requests}</span>
                  <span className="emp-dashboard__stat-sub">Awaiting manager decision</span>
                </article>
                <article className="emp-dashboard__stat-card emp-dashboard__stat-card--approved">
                  <span className="emp-dashboard__stat-label">Approved</span>
                  <span className="emp-dashboard__stat-value">{summary.approved_requests}</span>
                  <span className="emp-dashboard__stat-sub">Approved requests</span>
                </article>
                <article className="emp-dashboard__stat-card emp-dashboard__stat-card--rejected">
                  <span className="emp-dashboard__stat-label">Rejected</span>
                  <span className="emp-dashboard__stat-value">{summary.rejected_requests}</span>
                  <span className="emp-dashboard__stat-sub">Declined requests</span>
                </article>
              </div>
            </section>

            <section aria-labelledby="leave-balances-heading">
              <h2 id="leave-balances-heading" className="emp-dashboard__section-title">
                Leave Balances ({dashboard.year})
              </h2>
              {leaveBalances.length === 0 ? (
                <div className="emp-dashboard__card">
                  <p className="emp-dashboard__empty">
                    No leave balances have been allocated for {dashboard.year}.
                  </p>
                </div>
              ) : (
                <div className="emp-dashboard__balance-grid">
                  {leaveBalances.map((balance) => (
                    <article
                      key={balance.leave_type_id}
                      className={`emp-dashboard__balance-card ${getBalanceCardVariant(
                        balance.leave_type_name
                      )}`}
                    >
                      <h3 className="emp-dashboard__balance-name">
                        {balance.leave_type_name}
                      </h3>
                      <div>
                        <p className="emp-dashboard__balance-remaining">
                          {balance.remaining_days}
                        </p>
                        <span className="emp-dashboard__balance-caption">
                          days remaining
                        </span>
                      </div>
                      <div className="emp-dashboard__balance-breakdown">
                        <span>Allocated: {balance.allocated_days}</span>
                        <span>Used: {balance.used_days}</span>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </section>

            <section className="emp-dashboard__card" aria-labelledby="recent-requests-heading">
              <div className="emp-dashboard__card-header">
                <h2
                  id="recent-requests-heading"
                  className="emp-dashboard__section-title"
                  style={{ margin: 0 }}
                >
                  Recent Leave Requests
                </h2>
                <Link to="/leave/history" className="emp-dashboard__link">
                  View all history &rarr;
                </Link>
              </div>

              {recentRequests.length === 0 ? (
                <p className="emp-dashboard__empty">
                  You have not submitted any leave requests yet.
                </p>
              ) : (
                <div className="emp-dashboard__table-wrap">
                  <table className="emp-dashboard__table">
                    <thead>
                      <tr>
                        <th>Leave Type</th>
                        <th>Dates</th>
                        <th>Days</th>
                        <th>Reason</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {recentRequests.map((request) => (
                        <tr key={request.id}>
                          <td>{request.leave_type_name}</td>
                          <td>
                            {formatDate(request.start_date)} &ndash;{' '}
                            {formatDate(request.end_date)}
                          </td>
                          <td>{request.total_days}</td>
                          <td>{request.reason || '—'}</td>
                          <td>
                            <span className={getStatusBadgeClass(request.status)}>
                              {request.status}
                            </span>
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
  );
}

export default EmployeeDashboard;
