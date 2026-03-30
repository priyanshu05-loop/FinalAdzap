import { useMemo, useState } from 'react';
import { Show, useUser } from '@clerk/react';
import Hero from './components/Hero';
import ModeSelector from './components/ModeSelector';
import TextForm from './components/TextForm';
import ImageUpload from './components/ImageUpload';
import AdPreview from './components/AdPreview';
import LoadingSpinner from './components/LoadingSpinner';
import AuthPage from './components/AuthPage';
import { generateFromText, generateFromImage } from './api/adzap';
import './App.css';

const IMAGE_STEPS = [
  { icon: '01', label: 'Reading your visual style' },
  { icon: '02', label: 'Shaping a catchy campaign message' },
  { icon: '03', label: 'Designing your poster layout' },
  { icon: '04', label: 'Polishing the final ad' },
];

const TEXT_STEPS = [
  { icon: '01', label: 'Understanding your product idea' },
  { icon: '02', label: 'Writing bold ad copy' },
  { icon: '03', label: 'Composing a scroll-stopping poster' },
  { icon: '04', label: 'Packing it for your brand' },
];

export default function App() {
  const { user, isSignedIn } = useUser();
  const [screen, setScreen] = useState('login');
  const [mode, setMode] = useState('text');
  const [loading, setLoading] = useState(false);
  const [ad, setAd] = useState(null);
  const [error, setError] = useState(null);
  const [lastTextPrompt, setLastTextPrompt] = useState('');
  const [lastContact, setLastContact] = useState({
    email: null,
    phone: null,
    address: null,
    website: null,
  });
  const [lastFile, setLastFile] = useState(null);

  const welcomeText = useMemo(() => {
    if (!isSignedIn) return 'Sign in to unlock your ad studio and create polished campaign posters.';
    return `Welcome back, ${user?.firstName || user?.username || 'creator'}. Your next ad is waiting.`;
  }, [isSignedIn, user]);

  const handleTextSubmit = async (prompt, contact = {}) => {
    if (!isSignedIn) {
      setScreen('login');
      setError('Please sign in to generate an ad.');
      return;
    }

    const { email = null, phone = null, address = null, website = null } = contact;
    setError(null);
    setAd(null);
    setLoading(true);
    setLastTextPrompt(prompt);
    setLastContact({ email, phone, address, website });
    try {
      const result = await generateFromText(prompt, email, phone, address, website);
      setAd(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleImageSubmit = async (file, contact = {}) => {
    if (!isSignedIn) {
      setScreen('login');
      setError('Please sign in to generate an ad.');
      return;
    }

    const { email = null, phone = null, address = null, website = null } = contact;
    setError(null);
    setAd(null);
    setLoading(true);
    setLastFile(file);
    setLastContact({ email, phone, address, website });
    try {
      const result = await generateFromImage(file, email, phone, address, website);
      setAd(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = () => {
    if (mode === 'text' && lastTextPrompt) {
      handleTextSubmit(lastTextPrompt, lastContact);
    } else if (mode === 'image' && lastFile) {
      handleImageSubmit(lastFile, lastContact);
    }
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    setAd(null);
    setError(null);
  };

  const handleNavigate = (nextScreen) => {
    if (nextScreen === 'studio' && !isSignedIn) {
      setScreen('login');
      return;
    }
    setScreen(nextScreen);
  };

  return (
    <div className="app">
      <div className="bg-orbs">
        <div className="orb orb-1" />
        <div className="orb orb-2" />
        <div className="orb orb-3" />
      </div>
      <div className="grid-noise" />

      <div className="app-content">
        <Hero
          screen={isSignedIn ? 'studio' : screen}
          isSignedIn={isSignedIn}
          user={user}
          onNavigate={handleNavigate}
          welcomeText={welcomeText}
        />

        <Show when="signed-in">
          <main className="main-content container">
            <div className="studio-banner glass-card animate-in">
              <div>
                <p className="section-label">Creative Studio</p>
                <h2 className="studio-title">Build campaign-ready ads without the design headache</h2>
                <p className="studio-subtitle">
                  Switch between idea-first and image-first creation, then export your poster in the size you need.
                </p>
              </div>
              <div className="studio-highlights">
                <span className="studio-pill">Magnetic headlines</span>
                <span className="studio-pill">Smart poster layout</span>
                <span className="studio-pill">Brand details included</span>
              </div>
            </div>

            <div className="content-grid">
              <section className="input-panel">
                <ModeSelector mode={mode} onChange={handleModeChange} />

                {mode === 'text' ? (
                  <TextForm onSubmit={handleTextSubmit} loading={loading} />
                ) : (
                  <ImageUpload onSubmit={handleImageSubmit} loading={loading} />
                )}

                {error && (
                  <div className="error-banner animate-in">
                    <span>!</span>
                    <div>
                      <p className="error-title">Something needs attention</p>
                      <p className="error-msg">{error}</p>
                    </div>
                  </div>
                )}

                {!ad && !loading && !error && (
                  <div className="how-it-works glass-card animate-in">
                    <p className="section-label">How it works</p>
                    <div className="how-steps">
                      {mode === 'text' ? (
                        <>
                          <HowStep n="1" label="Share your product idea, offer, or campaign goal." />
                          <HowStep n="2" label="AdZap writes a clear headline, caption, and call to action." />
                          <HowStep n="3" label="Your poster is styled with a premium, social-ready layout." />
                          <HowStep n="4" label="Download or resize it for every platform." />
                        </>
                      ) : (
                        <>
                          <HowStep n="1" label="Upload a product or brand photo." />
                          <HowStep n="2" label="AdZap studies the scene and keeps the hero subject visible." />
                          <HowStep n="3" label="We write ad copy that matches the image mood." />
                          <HowStep n="4" label="The final poster blends photo, caption, CTA, and brand details." />
                        </>
                      )}
                    </div>
                  </div>
                )}
              </section>

              <section className="output-panel">
                {ad ? (
                  <AdPreview ad={ad} onRegenerate={handleRegenerate} />
                ) : !loading ? (
                  <div className="empty-state glass-card">
                    <div className="empty-icon">AZ</div>
                    <h3 className="empty-title">Your next campaign preview appears here</h3>
                    <p className="empty-sub">
                      {mode === 'text'
                        ? 'Describe your offer and we will turn it into a polished poster.'
                        : 'Upload a photo and we will transform it into a branded advertisement.'}
                    </p>
                    <div className="empty-platform-badges">
                      {['Instagram', 'Facebook', 'YouTube', 'LinkedIn', 'WhatsApp'].map((platform) => (
                        <span key={platform} className="badge badge-purple">{platform}</span>
                      ))}
                    </div>
                  </div>
                ) : null}
              </section>
            </div>
          </main>
        </Show>

        <Show when="signed-out">
          <main className="main-content container">
            <AuthPage mode={screen} onModeChange={setScreen} />
          </main>
        </Show>

        <footer className="app-footer">
          <p>Built for bold brands with <span className="gradient-text">AdZap</span> · FastAPI · React</p>
        </footer>
      </div>

      {loading && (
        <LoadingSpinner
          message={mode === 'text' ? 'Your ad is on the way...' : 'Your visual campaign is being crafted...'}
          subMessage={mode === 'text' ? 'Sharpening the message and styling the layout.' : 'Blending your photo with campaign-ready copy.'}
          steps={mode === 'image' ? IMAGE_STEPS : TEXT_STEPS}
        />
      )}
    </div>
  );
}

function HowStep({ n, label }) {
  return (
    <div className="how-step">
      <span className="how-number">{n}</span>
      <span className="how-label">{label}</span>
    </div>
  );
}
