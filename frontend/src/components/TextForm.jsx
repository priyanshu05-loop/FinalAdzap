import { useState } from 'react';
import './TextForm.css';

const EXAMPLE_PROMPTS = [
  'Premium leather running shoes ad for StrideX brand',
  'Refreshing cola drink advertisement for CoolSip',
  'Luxury gold jewelry poster for brand Aurum',
  'Wireless earbuds ad for SoundWave brand',
  'Organic skincare serum ad for GlowPure',
  'High-performance gaming laptop ad for AceBook',
];

export default function TextForm({ onSubmit, loading }) {
  const [prompt, setPrompt] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [address, setAddress] = useState('');
  const [website, setWebsite] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (prompt.trim() && !loading) {
      onSubmit(prompt.trim(), {
        email: email.trim() || null,
        phone: phone.trim() || null,
        address: address.trim() || null,
        website: website.trim() || null,
      });
    }
  };

  const fillExample = (example) => setPrompt(example);

  return (
    <form className="text-form glass-card animate-in" onSubmit={handleSubmit}>
      <div className="form-header">
        <p className="section-label">Your Ad Idea</p>
        <h2 className="form-title">Describe your product or campaign</h2>
      </div>

      <textarea
        className="textarea"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        placeholder="e.g. Generate a shoes advertisement for kkshoes brand..."
        rows={4}
        required
      />

      <div className="enhance-badge">
        <span className="enhance-dot" />
        <span>Your prompt will be <strong>AI-enhanced</strong> for cinematic quality</span>
      </div>

      <div className="contact-fields">
        <p className="contact-fields-label">Company details (optional - printed on poster)</p>

        <div className="contact-row">
          <div className="contact-input-wrap">
            <span className="contact-icon">@</span>
            <input
              type="email"
              className="contact-input"
              placeholder="company@email.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="contact-input-wrap">
            <span className="contact-icon">#</span>
            <input
              type="tel"
              className="contact-input"
              placeholder="+91 98765 43210"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </div>
        </div>

        <div className="contact-row">
          <div className="contact-input-wrap contact-input-wrap-wide">
            <span className="contact-icon">+</span>
            <input
              type="text"
              className="contact-input"
              placeholder="Store address / branch address"
              value={address}
              onChange={(e) => setAddress(e.target.value)}
            />
          </div>
        </div>

        <div className="contact-row">
          <div className="contact-input-wrap contact-input-wrap-wide">
            <span className="contact-icon">w</span>
            <input
              type="text"
              className="contact-input"
              placeholder="www.yourbrand.com"
              value={website}
              onChange={(e) => setWebsite(e.target.value)}
            />
          </div>
        </div>
      </div>

      <div className="examples">
        <p className="examples-label">Try an example:</p>
        <div className="example-chips">
          {EXAMPLE_PROMPTS.map((example) => (
            <button
              key={example}
              type="button"
              className="example-chip"
              onClick={() => fillExample(example)}
            >
              {example}
            </button>
          ))}
        </div>
      </div>

      <button
        type="submit"
        className="btn btn-primary btn-lg submit-btn"
        disabled={!prompt.trim() || loading}
      >
        {loading ? (
          <>
            <span className="spinner" />
            Generating Ad...
          </>
        ) : (
          <>Generate Ad</>
        )}
      </button>
    </form>
  );
}
