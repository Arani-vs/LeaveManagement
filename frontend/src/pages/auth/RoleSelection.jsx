import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import landingBg from '../../assets/slms-landing-bg.jpg';
import './RoleSelection.css';

function UserIcon() {
  return (
    <svg
      className="role-landing__icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
      <circle cx="12" cy="7" r="4" />
    </svg>
  );
}

function UsersIcon() {
  return (
    <svg
      className="role-landing__icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="4" />
      <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </svg>
  );
}

function ShieldCheckIcon() {
  return (
    <svg
      className="role-landing__icon"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
      <path d="m9 12 2 2 4-4" />
    </svg>
  );
}

const ROLE_OPTIONS = [
  {
    key: 'employee',
    label: 'Employee',
    path: '/login/employee',
    variant: 'role-landing__btn--employee',
    icon: <UserIcon />,
  },
  {
    key: 'manager',
    label: 'Manager',
    path: '/login/manager',
    variant: 'role-landing__btn--manager',
    icon: <UsersIcon />,
  },
  {
    key: 'admin',
    label: 'Admin',
    path: '/login/admin',
    variant: 'role-landing__btn--admin',
    icon: <ShieldCheckIcon />,
  },
];

function RoleSelection() {
  const navigate = useNavigate();

  useEffect(() => {
    document.title = 'Staff Leave Management System | Role Selection';
  }, []);

  return (
    <main
      className="role-landing"
      style={{ backgroundImage: `url(${landingBg})` }}
    >
      <div className="role-landing__overlay" aria-hidden="true" />

      <section
        className="role-landing__panel"
        aria-labelledby="role-landing-title"
      >
        <h1 id="role-landing-title" className="role-landing__heading">
          Welcome to the Staff Leave Management System
        </h1>
        <p className="role-landing__subtitle">
          Navigate forward by selecting your category
        </p>

        <div className="role-landing__actions">
          {ROLE_OPTIONS.map(({ key, label, path, variant, icon }) => (
            <button
              key={key}
              type="button"
              className={`role-landing__btn ${variant}`}
              onClick={() => navigate(path)}
            >
              {icon}
              <span>{label}</span>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}

export default RoleSelection;
