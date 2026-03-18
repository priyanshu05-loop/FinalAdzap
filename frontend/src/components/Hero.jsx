import './Hero.css';

export default function Hero() {
  return (
    <header className="hero">
      <div className="hero-logo">
        <div className="logo-icon">⚡</div>
        <span className="logo-text">Ad<span className="gradient-text">Zap</span></span>
      </div>
      <div className="hero-content">
        <div className="badge badge-purple hero-badge">
          <span>✦</span> AI-Powered Ad Generator
        </div>
        <h1 className="hero-title">
          Create Stunning Ads<br />
          <span className="gradient-text">In Seconds</span>
        </h1>
        <p className="hero-subtitle">
          From a simple text prompt or uploaded image, AdZap generates
          professional marketing copy, poster images, and resized assets for every platform — instantly.
        </p>
        <div className="hero-stats">
          <div className="stat">
            <span className="stat-value gradient-text">YOLO</span>
            <span className="stat-label">Object Detection</span>
          </div>
          <div className="stat-divider" />
          <div className="stat">
            <span className="stat-value gradient-text">BLIP</span>
            <span className="stat-label">Image Captioning</span>
          </div>
          <div className="stat-divider" />
          <div className="stat">
            <span className="stat-value gradient-text">Gemini</span>
            <span className="stat-label">Ad Generation</span>
          </div>
        </div>
      </div>
    </header>
  );
}
