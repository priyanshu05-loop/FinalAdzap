import './LoadingSpinner.css';

export default function LoadingSpinner({
  message = 'Your ad is on the way...',
  subMessage = 'We are shaping the copy, layout, and final poster.',
  steps = [],
}) {
  const defaultSteps = [
    { icon: '01', label: 'Reading your idea' },
    { icon: '02', label: 'Writing a bold campaign message' },
    { icon: '03', label: 'Styling the poster layout' },
    { icon: '04', label: 'Finishing your ad for preview' },
  ];

  const displaySteps = steps.length > 0 ? steps : defaultSteps;

  return (
    <div className="loading-overlay">
      <div className="loading-card glass-card">
        <div className="loading-ring">
          <div className="ring-outer" />
          <div className="ring-inner" />
          <span className="ring-icon">AZ</span>
        </div>
        <h3 className="loading-message">{message}</h3>
        <p className="loading-sub">{subMessage}</p>
        <div className="loading-steps">
          {displaySteps.map((step, index) => (
            <div key={index} className="loading-step" style={{ animationDelay: `${index * 0.12}s` }}>
              <span className="step-icon">{step.icon}</span>
              <span className="step-label">{step.label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
