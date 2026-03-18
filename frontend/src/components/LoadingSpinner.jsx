import './LoadingSpinner.css';

export default function LoadingSpinner({ message = 'Generating your ad...', steps = [] }) {
  const defaultSteps = [
    { icon: '🧠', label: 'Analyzing your input' },
    { icon: '✍️', label: 'Writing ad copy with Gemini' },
    { icon: '🎨', label: 'Generating ad poster' },
    { icon: '✅', label: 'Finalizing your ad' },
  ];

  const displaySteps = steps.length > 0 ? steps : defaultSteps;

  return (
    <div className="loading-overlay">
      <div className="loading-card glass-card">
        <div className="loading-ring">
          <div className="ring-outer" />
          <div className="ring-inner" />
          <span className="ring-icon">⚡</span>
        </div>
        <h3 className="loading-message">{message}</h3>
        <p className="loading-sub">AI is working its magic...</p>
        <div className="loading-steps">
          {displaySteps.map((step, i) => (
            <div key={i} className="loading-step" style={{ animationDelay: `${i * 0.6}s` }}>
              <span className="step-icon">{step.icon}</span>
              <span className="step-label">{step.label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
