import { useState } from 'react';
import Hero from './components/Hero';
import ModeSelector from './components/ModeSelector';
import TextForm from './components/TextForm';
import ImageUpload from './components/ImageUpload';
import AdPreview from './components/AdPreview';
import LoadingSpinner from './components/LoadingSpinner';
import { generateFromText, generateFromImage } from './api/adzap';
import './App.css';

const IMAGE_STEPS = [
  { icon: '👁️', label: 'Running YOLO object detection' },
  { icon: '💬', label: 'Generating caption with BLIP' },
  { icon: '✨', label: 'Writing ad copy with Gemini' },
  { icon: '🎨', label: 'Generating ad poster' },
];

export default function App() {
  const [mode, setMode] = useState('text');
  const [loading, setLoading] = useState(false);
  const [ad, setAd] = useState(null);
  const [error, setError] = useState(null);
  const [lastTextPrompt, setLastTextPrompt] = useState('');
  const [lastEmail, setLastEmail] = useState(null);
  const [lastPhone, setLastPhone] = useState(null);
  const [lastFile, setLastFile] = useState(null);

  const handleTextSubmit = async (prompt, email = null, phone = null) => {
    setError(null);
    setAd(null);
    setLoading(true);
    setLastTextPrompt(prompt);
    setLastEmail(email);
    setLastPhone(phone);
    try {
      const result = await generateFromText(prompt, email, phone);
      setAd(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleImageSubmit = async (file) => {
    setError(null);
    setAd(null);
    setLoading(true);
    setLastFile(file);
    try {
      const result = await generateFromImage(file);
      setAd(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = () => {
    if (mode === 'text' && lastTextPrompt) {
      handleTextSubmit(lastTextPrompt, lastEmail, lastPhone);
    } else if (mode === 'image' && lastFile) {
      handleImageSubmit(lastFile);
    }
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    setAd(null);
    setError(null);
  };

  return (
    <div className="app">
      {/* Ambient background orbs */}
      <div className="bg-orbs">
        <div className="orb orb-1" />
        <div className="orb orb-2" />
        <div className="orb orb-3" />
      </div>

      <div className="app-content">
        {/* Hero */}
        <Hero />

        {/* Main Content */}
        <main className="main-content container">
          <div className="content-grid">
            {/* Left: Input Panel */}
            <section className="input-panel">
              <ModeSelector mode={mode} onChange={handleModeChange} />

              {mode === 'text' ? (
                <TextForm onSubmit={handleTextSubmit} loading={loading} />
              ) : (
                <ImageUpload onSubmit={handleImageSubmit} loading={loading} />
              )}

              {/* Error */}
              {error && (
                <div className="error-banner animate-in">
                  <span>⚠️</span>
                  <div>
                    <p className="error-title">Something went wrong</p>
                    <p className="error-msg">{error}</p>
                  </div>
                </div>
              )}

              {/* How it works */}
              {!ad && !loading && !error && (
                <div className="how-it-works glass-card animate-in">
                  <p className="section-label">How it works</p>
                  <div className="how-steps">
                    {mode === 'text' ? (
                      <>
                        <HowStep n="1" label="Describe your product or campaign idea" />
                        <HowStep n="2" label="Gemini generates headline, description, and CTA" />
                        <HowStep n="3" label="AI creates a professional ad poster for you" />
                        <HowStep n="4" label="Resize & download for any social platform" />
                      </>
                    ) : (
                      <>
                        <HowStep n="1" label="Upload any product or scene image" />
                        <HowStep n="2" label="YOLO detects all objects in the image" />
                        <HowStep n="3" label="BLIP generates a scene description" />
                        <HowStep n="4" label="Gemini writes targeted ad copy for it" />
                      </>
                    )}
                  </div>
                </div>
              )}
            </section>

            {/* Right: Ad Preview */}
            <section className="output-panel">
              {ad ? (
                <AdPreview ad={ad} onRegenerate={handleRegenerate} />
              ) : !loading ? (
                <div className="empty-state glass-card">
                  <div className="empty-icon">⚡</div>
                  <h3 className="empty-title">Your ad will appear here</h3>
                  <p className="empty-sub">
                    {mode === 'text'
                      ? 'Enter a description and click Generate Ad'
                      : 'Upload an image and click Detect & Generate Ad'}
                  </p>
                  <div className="empty-platform-badges">
                    {['Instagram', 'Facebook', 'YouTube', 'LinkedIn', 'WhatsApp'].map((p) => (
                      <span key={p} className="badge badge-purple">{p}</span>
                    ))}
                  </div>
                </div>
              ) : null}
            </section>
          </div>
        </main>

        {/* Footer */}
        <footer className="app-footer">
          <p>Built with ⚡ <span className="gradient-text">AdZap</span> · YOLO · BLIP · Gemini · FastAPI · React</p>
        </footer>
      </div>

      {/* Loading Overlay */}
      {loading && (
        <LoadingSpinner
          message={mode === 'text' ? 'Generating your ad...' : 'Analyzing image & generating ad...'}
          steps={mode === 'image' ? IMAGE_STEPS : []}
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
