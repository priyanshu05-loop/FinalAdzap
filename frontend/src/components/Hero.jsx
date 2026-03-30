import { Show, UserButton } from '@clerk/react';
import './Hero.css';

export default function Hero({ screen, isSignedIn, user, onNavigate, welcomeText }) {
  return (
    <header className="hero">
      <div className="container hero-nav">
        <button className="hero-brand" type="button" onClick={() => onNavigate(isSignedIn ? 'studio' : 'login')}>
          <div className="logo-icon">A</div>
          <span className="logo-text">Ad<span className="gradient-text">Zap</span></span>
        </button>

        <div className="hero-nav-actions">
          <button
            className={`hero-nav-link ${screen === 'studio' ? 'active' : ''}`}
            type="button"
            onClick={() => onNavigate('studio')}
          >
            Studio
          </button>

          <Show when="signed-out">
            <button
              className={`hero-nav-link ${screen === 'login' ? 'active' : ''}`}
              type="button"
              onClick={() => onNavigate('login')}
            >
              Login
            </button>
            <button
              className={`hero-nav-link ${screen === 'register' ? 'active' : ''}`}
              type="button"
              onClick={() => onNavigate('register')}
            >
              Register
            </button>
          </Show>

          <Show when="signed-in">
            <div className="hero-user-chip">
              <span className="hero-user-name">{user?.firstName || user?.username || 'Creator'}</span>
              <UserButton afterSignOutUrl="/" />
            </div>
          </Show>
        </div>
      </div>

      <div className="container hero-body">
        <div className="hero-copy">
          <div className="badge badge-purple hero-badge">
            <span>Now crafting campaign-ready visuals</span>
          </div>
          <h1 className="hero-title">
            Build scroll-stopping ads
            <span className="gradient-text"> with your own brand story</span>
          </h1>
          <p className="hero-subtitle">{welcomeText}</p>

          <div className="hero-actions">
            <button className="btn btn-primary" type="button" onClick={() => onNavigate(isSignedIn ? 'studio' : 'login')}>
              {isSignedIn ? 'Open Studio' : 'Sign In to Start'}
            </button>
            <Show when="signed-out">
              <button className="btn btn-secondary" type="button" onClick={() => onNavigate('register')}>
                Create Account
              </button>
            </Show>
          </div>

          <div className="hero-stats">
            <div className="stat">
              <span className="stat-value gradient-text">Photo + Copy</span>
              <span className="stat-label">One polished poster</span>
            </div>
            <div className="stat-divider" />
            <div className="stat">
              <span className="stat-value gradient-text">Brand Details</span>
              <span className="stat-label">Address, email, phone, website</span>
            </div>
            <div className="stat-divider" />
            <div className="stat">
              <span className="stat-value gradient-text">Multi-Platform</span>
              <span className="stat-label">Resize and download in one place</span>
            </div>
          </div>
        </div>

        <div className="hero-spotlight glass-card">
          <p className="section-label">Why brands love it</p>
          <div className="spotlight-stack">
            <div className="spotlight-item">
              <span className="spotlight-number">01</span>
              <div>
                <h3>Sharper message</h3>
                <p>Turn rough ideas into clean, campaign-ready headlines and captions.</p>
              </div>
            </div>
            <div className="spotlight-item">
              <span className="spotlight-number">02</span>
              <div>
                <h3>Faster visual output</h3>
                <p>Blend your product image with a layout that feels designed, not random.</p>
              </div>
            </div>
            <div className="spotlight-item">
              <span className="spotlight-number">03</span>
              <div>
                <h3>Protected creative space</h3>
                <p>Sign in once, then create ads in a secure studio tied to your own account.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
