import { useEffect, useMemo, useRef, useState } from 'react';
import { Show, useUser } from '@clerk/react';
import Hero from './components/Hero';
import ModeSelector from './components/ModeSelector';
import TextForm from './components/TextForm';
import ImageUpload from './components/ImageUpload';
import AdPreview from './components/AdPreview';
import LoadingSpinner from './components/LoadingSpinner';
import AuthPage from './components/AuthPage';
import { fetchHistory, generateFromImage, generateFromText, optimizePrompt } from './api/adzap';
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
  const studioRef = useRef(null);
  const [screen, setScreen] = useState('login');
  const [mode, setMode] = useState('text');
  const [loading, setLoading] = useState(false);
  const [ad, setAd] = useState(null);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyError, setHistoryError] = useState(null);
  const [assistantState, setAssistantState] = useState({ loading: false, data: null, error: null });
  const [lastTextPrompt, setLastTextPrompt] = useState('');
  const [lastContact, setLastContact] = useState({ email: null, phone: null, address: null, website: null });
  const [lastPlatform, setLastPlatform] = useState('instagram');
  const [lastFile, setLastFile] = useState(null);

  const welcomeText = useMemo(() => {
    if (!isSignedIn) return 'Sign in to unlock your ad studio and create polished campaign posters.';
    return `Welcome back, ${user?.firstName || user?.username || 'creator'}. Your next ad is waiting.`;
  }, [isSignedIn, user]);

  useEffect(() => {
    if (!isSignedIn) return;
    loadHistory();
  }, [isSignedIn]);

  const loadHistory = async () => {
    try {
      setHistoryError(null);
      const items = await fetchHistory(12);
      setHistory(items);
    } catch (err) {
      setHistoryError(err.message);
    }
  };

  const runAssistant = async (promptValue, nextMode) => {
    if (!promptValue || promptValue.trim().length < 3) {
      setAssistantState({ loading: false, data: null, error: 'Prompt thoda aur detail me likho so assistant help kar sake.' });
      return;
    }
    setAssistantState({ loading: true, data: null, error: null });
    try {
      const result = await optimizePrompt(promptValue.trim(), nextMode);
      setAssistantState({ loading: false, data: result, error: null });
    } catch (err) {
      setAssistantState({ loading: false, data: null, error: err.message });
    }
  };

  const handleTextSubmit = async (prompt, contact = {}, platform = 'instagram') => {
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
    setLastPlatform(platform);
    setLastContact({ email, phone, address, website });
    try {
      const result = await generateFromText(prompt, email, phone, address, website, platform);
      setAd(result);
      await loadHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleImageSubmit = async (file, contact = {}, platform = 'instagram') => {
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
    setLastPlatform(platform);
    setLastContact({ email, phone, address, website });
    try {
      const result = await generateFromImage(file, email, phone, address, website, platform);
      setAd(result);
      await loadHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = () => {
    if (mode === 'text' && lastTextPrompt) {
      handleTextSubmit(lastTextPrompt, lastContact, lastPlatform);
    } else if (mode === 'image' && lastFile) {
      handleImageSubmit(lastFile, lastContact, lastPlatform);
    }
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    setAd(null);
    setError(null);
    setAssistantState({ loading: false, data: null, error: null });
  };

  const handleNavigate = (nextScreen) => {
    if (nextScreen === 'studio') {
      if (!isSignedIn) {
        setScreen('login');
        return;
      }
      setScreen('studio');
      requestAnimationFrame(() => {
        studioRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
      return;
    }
    setScreen(nextScreen);
  };

  const openHistoryItem = (item) => {
    setMode(item.mode || 'text');
    setAd({
      ...item,
      platform: item.platform || 'instagram',
      image_url: item.image_url || item.metadata?.image_url || null,
      source_image_url: item.source_image_url || item.metadata?.source_image_url || null,
      mode: item.mode,
      company_email: item.metadata?.company_email || null,
      company_phone: item.metadata?.company_phone || null,
      company_address: item.metadata?.company_address || null,
      company_website: item.metadata?.company_website || null,
    });
    setLastTextPrompt(item.original_prompt || '');
    setLastPlatform(item.platform || 'instagram');
    requestAnimationFrame(() => {
      studioRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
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
          <main ref={studioRef} className="main-content container">
            <div className="studio-banner glass-card animate-in">
              <div>
                <p className="section-label">Creative Studio</p>
                <h2 className="studio-title">Build campaign-ready ads without the design headache</h2>
                <p className="studio-subtitle">
                  Switch between idea-first and image-first creation, pick your target platform, and keep every generated ad in one history view.
                </p>
              </div>
              <div className="studio-highlights">
                <span className="studio-pill">Platform aware</span>
                <span className="studio-pill">History saved</span>
                <span className="studio-pill">Feedback + regenerate</span>
              </div>
            </div>

            <div className="content-grid">
              <section className="input-panel">
                <ModeSelector mode={mode} onChange={handleModeChange} />

                {mode === 'text' ? (
                  <TextForm onSubmit={handleTextSubmit} loading={loading} onAssist={runAssistant} assistantState={assistantState} />
                ) : (
                  <ImageUpload onSubmit={handleImageSubmit} loading={loading} onAssist={runAssistant} assistantState={assistantState} />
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

                <div className="assistant-panel glass-card animate-in">
                  <div className="assistant-head">
                    <div>
                      <p className="section-label">AI Assistant</p>
                      <h3 className="assistant-title">Prompt suggestions before you generate</h3>
                    </div>
                  </div>
                  {assistantState.loading && <p className="assistant-copy">Assistant best prompt strategy nikal raha hai...</p>}
                  {assistantState.error && <p className="assistant-copy assistant-error">{assistantState.error}</p>}
                  {!assistantState.loading && !assistantState.error && !assistantState.data && (
                    <p className="assistant-copy">Prompt ya image context enter karke "Ask AI Assistant" dabao. Hum better wording, strategy aur top variations dikhayenge.</p>
                  )}
                  {assistantState.data && (
                    <div className="assistant-results">
                      <div className="assistant-highlight">
                        <span className="assistant-pill">{assistantState.data.strategy}</span>
                        <p>{assistantState.data.optimized_prompt}</p>
                      </div>
                      <div className="assistant-list">
                        {assistantState.data.ranked_variations.map((item) => (
                          <div key={item.strategy} className="assistant-list-item">
                            <strong>{item.strategy}</strong>
                            <span>{item.prompt}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                {!ad && !loading && !error && (
                  <div className="how-it-works glass-card animate-in">
                    <p className="section-label">How it works</p>
                    <div className="how-steps">
                      {mode === 'text' ? (
                        <>
                          <HowStep n="1" label="Share your product idea, offer, or campaign goal." />
                          <HowStep n="2" label="Pick the platform where you want the ad first." />
                          <HowStep n="3" label="Use AI assistant if you want sharper copy before generation." />
                          <HowStep n="4" label="Generate, rate, regenerate, and revisit from history." />
                        </>
                      ) : (
                        <>
                          <HowStep n="1" label="Upload a clear product photo, like an OLX listing hero image." />
                          <HowStep n="2" label="Pick the target platform before generation." />
                          <HowStep n="3" label="We keep the product visible and build a cleaner listing-style ad." />
                          <HowStep n="4" label="Download it, leave feedback, or reopen it later from history." />
                        </>
                      )}
                    </div>
                  </div>
                )}
              </section>

              <section className="output-panel">
                {ad ? (
                  <AdPreview ad={ad} onRegenerate={handleRegenerate} onFeedbackSaved={loadHistory} />
                ) : !loading ? (
                  <div className="empty-state glass-card">
                    <div className="empty-icon">AZ</div>
                    <h3 className="empty-title">Your next campaign preview appears here</h3>
                    <p className="empty-sub">
                      {mode === 'text'
                        ? 'Describe your offer, choose the destination platform, and we will turn it into a polished poster.'
                        : 'Upload a product photo and we will transform it into a cleaner, photo-led advertisement.'}
                    </p>
                  </div>
                ) : null}

                <div className="history-panel glass-card animate-in">
                  <div className="history-head">
                    <div>
                      <p className="section-label">History</p>
                      <h3 className="history-title">See generated ads again</h3>
                    </div>
                    <button type="button" className="btn btn-secondary btn-sm" onClick={loadHistory}>
                      Refresh
                    </button>
                  </div>
                  {historyError && <p className="history-empty">{historyError}</p>}
                  {!historyError && history.length === 0 && (
                    <p className="history-empty">Abhi tak koi generated ad saved nahi hai.</p>
                  )}
                  <div className="history-list">
                    {history.map((item) => (
                      <button key={item.generation_id} type="button" className="history-item" onClick={() => openHistoryItem(item)}>
                        <div className="history-item-top">
                          <span className="history-mode">{item.mode}</span>
                          <span className="history-platform">{item.platform}</span>
                        </div>
                        <strong>{item.headline}</strong>
                        <p>{item.description}</p>
                        <span className="history-time">{new Date(item.created_at).toLocaleString()}</span>
                      </button>
                    ))}
                  </div>
                </div>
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
