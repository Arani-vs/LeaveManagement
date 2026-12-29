import { Link } from 'react-router-dom';
import './LoginLayout.css';

function LoginIllustration() {
  return (
    <svg
      className="login-layout__illustration"
      viewBox="0 0 400 300"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="Calendar, clock, and plant illustration"
    >
      {/* Soft backdrop */}
      <ellipse cx="200" cy="264" rx="154" ry="16" fill="#DED9F9" />

      {/* Calendar illustration */}
      <rect x="64" y="62" width="196" height="176" rx="16" fill="#FDFCFF" stroke="#E2DFF6" strokeWidth="2" />
      <path d="M64 78C64 69.1634 71.1634 62 80 62H244C252.837 62 260 69.1634 260 78V106H64V78Z" fill="#5F48C6" />
      <rect x="102" y="48" width="12" height="26" rx="6" fill="#2F2C5A" />
      <rect x="210" y="48" width="12" height="26" rx="6" fill="#2F2C5A" />
      <circle cx="108" cy="84" r="4" fill="#EDEAFD" />
      <circle cx="216" cy="84" r="4" fill="#EDEAFD" />

      {/* Calendar grid cells */}
      <rect x="84" y="124" width="30" height="24" rx="6" fill="#F1F1FE" />
      <rect x="124" y="124" width="30" height="24" rx="6" fill="#DED9F9" />
      <rect x="164" y="124" width="30" height="24" rx="6" fill="#C9F2E6" />
      <rect x="204" y="124" width="30" height="24" rx="6" fill="#F1F1FE" />

      <rect x="84" y="158" width="30" height="24" rx="6" fill="#F1F1FE" />
      <rect x="124" y="158" width="30" height="24" rx="6" fill="#D7E6FF" />
      <rect x="164" y="158" width="30" height="24" rx="6" fill="#5F48C6" />
      <rect x="204" y="158" width="30" height="24" rx="6" fill="#F1F1FE" />

      <rect x="84" y="192" width="30" height="24" rx="6" fill="#FFE3E0" />
      <rect x="124" y="192" width="30" height="24" rx="6" fill="#F1F1FE" />
      <rect x="164" y="192" width="30" height="24" rx="6" fill="#F1F1FE" />
      <rect x="204" y="192" width="30" height="24" rx="6" fill="#C9F2E6" />

      {/* Clock illustration */}
      <circle cx="282" cy="112" r="48" fill="#FDFCFF" stroke="#5F48C6" strokeWidth="4" />
      <circle cx="282" cy="112" r="38" fill="#F1F1FE" />
      <line x1="282" y1="112" x2="282" y2="86" stroke="#2F2C5A" strokeWidth="4" strokeLinecap="round" />
      <line x1="282" y1="112" x2="302" y2="122" stroke="#5F48C6" strokeWidth="4" strokeLinecap="round" />
      <circle cx="282" cy="112" r="4.5" fill="#2F2C5A" />

      {/* Plant illustration */}
      <path d="M312 204H352L346 254H318L312 204Z" fill="#2F2C5A" />
      <rect x="308" y="196" width="48" height="10" rx="5" fill="#5F48C6" />
      <path d="M332 196V154" stroke="#16794F" strokeWidth="3.5" strokeLinecap="round" />
      <path d="M332 178C316 178 306 166 308 152C322 152 332 162 332 178Z" fill="#C9F2E6" stroke="#16794F" strokeWidth="2" />
      <path d="M332 168C348 168 358 156 356 142C342 142 332 152 332 168Z" fill="#C9F2E6" stroke="#16794F" strokeWidth="2" />
      <path d="M332 154C324 140 326 126 334 120C342 128 340 142 332 154Z" fill="#C9F2E6" stroke="#16794F" strokeWidth="2" />
    </svg>
  );
}

function LoginLayout({
  title,
  subtitle,
  logo,
  backTo = '/',
  backLabel = 'Back to role selection',
  children,
}) {
  return (
    <div className="login-layout">
      <aside className="login-layout__left">
        <div className="login-layout__brand-panel">
          <LoginIllustration />
          <div className="login-layout__copy">
            <h1 className="login-layout__system-title">
              Staff Leave Management System
            </h1>
            <p className="login-layout__system-subtitle">
              Plan &bull; Apply &bull; Manage
            </p>
          </div>
        </div>
      </aside>

      <main className="login-layout__right">
        <section className="login-layout__card" aria-label="Login container">
          <div className="login-layout__logo-area">
            {logo || (
              <>
                <span className="login-layout__logo-mark" aria-hidden="true">
                  SLMS
                </span>
                <div className="login-layout__logo-text">
                  <span className="login-layout__logo-name">SLMS Portal</span>
                  <span className="login-layout__logo-tag">
                    Staff Leave Management
                  </span>
                </div>
              </>
            )}
          </div>

          {(title || subtitle) && (
            <header className="login-layout__header">
              {title && <h2 className="login-layout__title">{title}</h2>}
              {subtitle && <p className="login-layout__subtitle">{subtitle}</p>}
            </header>
          )}

          <div className="login-layout__content">{children}</div>

          {backTo && (
            <div className="login-layout__footer">
              <Link className="login-layout__back-link" to={backTo}>
                &larr; {backLabel}
              </Link>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default LoginLayout;
