import { SignIn, SignUp } from '@clerk/react';
import './AuthPage.css';

const clerkAppearance = {
  variables: {
    colorPrimary: '#8f6bff',
    colorBackground: 'rgba(14, 18, 35, 0.9)',
    colorInputBackground: 'rgba(255, 255, 255, 0.04)',
    colorInputText: '#f6f2ff',
    colorText: '#f6f2ff',
    colorTextSecondary: '#aab4d6',
    colorDanger: '#ff7d91',
    borderRadius: '16px',
    fontFamily: 'Manrope, sans-serif',
  },
  elements: {
    card: {
      boxShadow: 'none',
      border: '1px solid rgba(255,255,255,0.08)',
      background: 'transparent',
      width: '100%',
    },
    rootBox: {
      width: '100%',
    },
    headerTitle: {
      fontFamily: 'Space Grotesk, sans-serif',
      color: '#f6f2ff',
      fontSize: '2rem',
      fontWeight: '700',
    },
    headerSubtitle: {
      color: '#aab4d6',
    },
    formButtonPrimary: {
      background: 'linear-gradient(135deg, #ff8a63 0%, #8f6bff 55%, #53d6c6 100%)',
      border: 'none',
      color: '#fff',
      fontFamily: 'Space Grotesk, sans-serif',
      fontWeight: '700',
      boxShadow: '0 8px 32px rgba(143, 107, 255, 0.32)',
    },
    formFieldInput: {
      minHeight: '48px',
      color: '#f6f2ff',
    },
    footerActionLink: {
      color: '#ff8a63',
    },
    identityPreviewText: {
      color: '#f6f2ff',
    },
    socialButtonsBlockButton: {
      background: 'rgba(255,255,255,0.04)',
      border: '1px solid rgba(255,255,255,0.08)',
      color: '#f6f2ff',
    },
    dividerLine: {
      background: 'rgba(255,255,255,0.08)',
    },
    dividerText: {
      color: '#66709a',
    },
    formFieldLabel: {
      color: '#aab4d6',
    },
  },
};

export default function AuthPage({ mode, onModeChange }) {
  const isLogin = mode !== 'register';

  return (
    <section className="auth-shell animate-in">
      <div className="auth-showcase glass-card">
        <p className="section-label">Brand Launchpad</p>
        <h2 className="auth-showcase-title">Design ads that look ready for the spotlight</h2>
        <p className="auth-showcase-subtitle">
          Sign in to unlock your studio, create premium ad posters, and keep every campaign tied to your account.
        </p>

        <div className="auth-feature-stack">
          <div className="auth-feature-card">
            <span className="auth-feature-kicker">01</span>
            <h3>Protected creation flow</h3>
            <p>Only signed-in users can generate posters, so your creative workspace stays personal and secure.</p>
          </div>
          <div className="auth-feature-card">
            <span className="auth-feature-kicker">02</span>
            <h3>Fast account access</h3>
            <p>Create your account in seconds and jump straight into idea-to-ad or photo-to-ad mode.</p>
          </div>
          <div className="auth-feature-card">
            <span className="auth-feature-kicker">03</span>
            <h3>Consistent brand output</h3>
            <p>Save your workflow and keep generating polished creatives with your own brand details.</p>
          </div>
        </div>
      </div>

      <div className="auth-panel glass-card">
        <div className="auth-tabs">
          <button
            className={`auth-tab ${isLogin ? 'active' : ''}`}
            type="button"
            onClick={() => onModeChange('login')}
          >
            Login
          </button>
          <button
            className={`auth-tab ${!isLogin ? 'active' : ''}`}
            type="button"
            onClick={() => onModeChange('register')}
          >
            Register
          </button>
        </div>

        <div className="auth-copy">
          <h1 className="auth-title">
            {isLogin ? 'Welcome back to your ad studio' : 'Create your AdZap account'}
          </h1>
          <p className="auth-subtitle">
            {isLogin
              ? 'Log in with Clerk to start generating premium posters.'
              : 'Register with Clerk and unlock your creative studio.'}
          </p>
        </div>

        <div className="clerk-shell">
          {isLogin ? (
            <SignIn
              appearance={clerkAppearance}
              routing="virtual"
              signUpUrl="#register"
              fallbackRedirectUrl="/"
            />
          ) : (
            <SignUp
              appearance={clerkAppearance}
              routing="virtual"
              signInUrl="#login"
              fallbackRedirectUrl="/"
            />
          )}
        </div>
      </div>
    </section>
  );
}
