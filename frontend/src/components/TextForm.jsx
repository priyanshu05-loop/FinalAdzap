import { useState } from 'react';
import './TextForm.css';

const EXAMPLE_PROMPTS = [
  'Luxury gold jewelry for modern women',
  'High performance football boots for athletes',
  'Organic skincare products for daily glow',
  'Premium wireless headphones for music lovers',
];

export default function TextForm({ onSubmit, loading }) {
  const [prompt, setPrompt] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (prompt.trim() && !loading) onSubmit(prompt.trim());
  };

  const fillExample = (ex) => setPrompt(ex);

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
        placeholder="e.g. Generate an ad for luxury gold jewelry for women..."
        rows={4}
        required
      />

      <div className="examples">
        <p className="examples-label">✦ Try an example:</p>
        <div className="example-chips">
          {EXAMPLE_PROMPTS.map((ex) => (
            <button
              key={ex}
              type="button"
              className="example-chip"
              onClick={() => fillExample(ex)}
            >
              {ex}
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
          <>⚡ Generate Ad</>
        )}
      </button>
    </form>
  );
}
