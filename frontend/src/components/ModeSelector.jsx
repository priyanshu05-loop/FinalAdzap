import './ModeSelector.css';

export default function ModeSelector({ mode, onChange }) {
  return (
    <div className="mode-selector">
      <button
        className={`mode-tab ${mode === 'text' ? 'active' : ''}`}
        onClick={() => onChange('text')}
      >
        <span className="mode-icon">T</span>
        <span className="mode-label">Idea to Ad</span>
        <span className="mode-desc">Describe your campaign concept</span>
      </button>
      <button
        className={`mode-tab ${mode === 'image' ? 'active' : ''}`}
        onClick={() => onChange('image')}
      >
        <span className="mode-icon">I</span>
        <span className="mode-label">Photo to Ad</span>
        <span className="mode-desc">Upload a product or brand photo</span>
      </button>
    </div>
  );
}
