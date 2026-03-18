import './ModeSelector.css';

export default function ModeSelector({ mode, onChange }) {
  return (
    <div className="mode-selector">
      <button
        className={`mode-tab ${mode === 'text' ? 'active' : ''}`}
        onClick={() => onChange('text')}
      >
        <span className="mode-icon">✍️</span>
        <span className="mode-label">Text → Ad</span>
        <span className="mode-desc">Describe your ad idea</span>
      </button>
      <button
        className={`mode-tab ${mode === 'image' ? 'active' : ''}`}
        onClick={() => onChange('image')}
      >
        <span className="mode-icon">📸</span>
        <span className="mode-label">Image → Ad</span>
        <span className="mode-desc">Upload a product image</span>
      </button>
    </div>
  );
}
