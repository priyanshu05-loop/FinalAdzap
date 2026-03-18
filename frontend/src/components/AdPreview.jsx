import { useState } from 'react';
import { resizeImage, getImageUrl } from '../api/adzap';
import './AdPreview.css';

export default function AdPreview({ ad, onRegenerate }) {
  const [activeTab, setActiveTab] = useState('preview');
  const [resizing, setResizing] = useState(false);
  const [resizedUrl, setResizedUrl] = useState(null);
  const [activePlatform, setActivePlatform] = useState(null);

  const platforms = [
    { key: 'instagram', label: 'Instagram', size: '1080×1080', icon: '📸' },
    { key: 'facebook',  label: 'Facebook',  size: '1200×628', icon: '👍' },
    { key: 'youtube',   label: 'YouTube',   size: '1280×720', icon: '▶️' },
    { key: 'linkedin',  label: 'LinkedIn',  size: '1104×736', icon: '💼' },
    { key: 'whatsapp',  label: 'WhatsApp',  size: '512×512',  icon: '💬' },
  ];

  const handleResize = async (platform) => {
    if (!ad.image_url) return;
    setResizing(true);
    setActivePlatform(platform);
    try {
      const result = await resizeImage(ad.image_url, platform);
      setResizedUrl(getImageUrl(result.image_url));
    } catch (err) {
      console.error(err);
    } finally {
      setResizing(false);
    }
  };

  const downloadImage = (url, label) => {
    const a = document.createElement('a');
    a.href = url;
    a.download = `adzap-ad-${label}.png`;
    a.click();
  };

  const adImageUrl = getImageUrl(ad.image_url);

  return (
    <div className="ad-preview animate-in">
      {/* Header */}
      <div className="preview-header">
        <div>
          <p className="section-label">Generated Advertisement</p>
          <h2 className="preview-title">Your Ad is Ready! 🎉</h2>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={onRegenerate}>
          🔄 Regenerate
        </button>
      </div>

      {/* Tabs */}
      <div className="preview-tabs">
        <button
          className={`preview-tab ${activeTab === 'preview' ? 'active' : ''}`}
          onClick={() => setActiveTab('preview')}
        >Ad Preview</button>
        <button
          className={`preview-tab ${activeTab === 'resize' ? 'active' : ''}`}
          onClick={() => setActiveTab('resize')}
        >Platform Resize</button>
      </div>

      {activeTab === 'preview' && (
        <div className="preview-body">
          {/* Ad Copy */}
          <div className="ad-copy-card glass-card">
            <div className="ad-copy-content">
              <div className="ad-copy-tag badge badge-purple">✦ Headline</div>
              <h3 className="ad-headline">{ad.headline}</h3>
              <p className="ad-description">{ad.description}</p>
              <div className="ad-cta-row">
                <span className="ad-cta-badge">{ad.cta}</span>
                <span className="ad-platform badge badge-pink">
                  {ad.platform}
                </span>
              </div>
            </div>
          </div>

          {/* Ad Image */}
          {adImageUrl && (
            <div className="ad-image-container glass-card">
              <p className="section-label ad-image-label">Generated Ad Poster</p>
              <img
                src={adImageUrl}
                alt="Generated advertisement poster"
                className="ad-image"
              />
              <div className="ad-image-actions">
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => downloadImage(adImageUrl, 'original')}
                >
                  ↓ Download
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'resize' && (
        <div className="resize-body">
          <p className="resize-hint">
            Click a platform to resize your ad to the optimal dimensions.
          </p>
          <div className="platform-grid">
            {platforms.map((p) => (
              <button
                key={p.key}
                className={`platform-card glass-card ${activePlatform === p.key ? 'selected' : ''}`}
                onClick={() => handleResize(p.key)}
                disabled={resizing}
              >
                <span className="plat-icon">{p.icon}</span>
                <span className="plat-label">{p.label}</span>
                <span className="plat-size">{p.size}</span>
                {activePlatform === p.key && resizing && (
                  <span className="plat-spinner spinner" />
                )}
              </button>
            ))}
          </div>

          {resizedUrl && !resizing && (
            <div className="resized-result animate-in glass-card">
              <p className="section-label" style={{ marginBottom: 12 }}>
                Resized for {activePlatform}
              </p>
              <img src={resizedUrl} alt="Resized ad" className="resized-image" />
              <button
                className="btn btn-primary btn-sm"
                style={{ marginTop: 16, alignSelf: 'flex-start' }}
                onClick={() => downloadImage(resizedUrl, activePlatform)}
              >
                ↓ Download {activePlatform} version
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
