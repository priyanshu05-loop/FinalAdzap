import { useState } from 'react';
import { getImageUrl, resizeImage, submitFeedback } from '../api/adzap';
import './AdPreview.css';

export default function AdPreview({ ad, onRegenerate, onFeedbackSaved }) {
  const [activeTab, setActiveTab] = useState('preview');
  const [resizing, setResizing] = useState(false);
  const [resizedUrl, setResizedUrl] = useState(null);
  const [activePlatform, setActivePlatform] = useState(null);
  const [feedbackBusy, setFeedbackBusy] = useState(false);
  const [feedbackMessage, setFeedbackMessage] = useState(null);

  const platforms = [
    { key: 'instagram', label: 'Instagram', size: '1080x1080', icon: 'IG' },
    { key: 'facebook', label: 'Facebook', size: '1200x628', icon: 'FB' },
    { key: 'youtube', label: 'YouTube', size: '1280x720', icon: 'YT' },
    { key: 'linkedin', label: 'LinkedIn', size: '1104x736', icon: 'IN' },
    { key: 'whatsapp', label: 'WhatsApp', size: '512x512', icon: 'WA' },
    { key: 'olx', label: 'OLX', size: '1200x900', icon: 'OLX' },
  ];

  const contactItems = [
    ad.company_email && `Email: ${ad.company_email}`,
    ad.company_phone && `Phone: ${ad.company_phone}`,
    ad.company_address && `Address: ${ad.company_address}`,
    ad.company_website && `Website: ${ad.company_website}`,
  ].filter(Boolean);

  const adImageUrl = getImageUrl(ad.image_url);
  const sourceImageUrl = getImageUrl(ad.source_image_url);

  const handleResize = async (platform) => {
    if (!ad.image_url) return;
    setResizing(true);
    setActivePlatform(platform);
    try {
      const result = await resizeImage(ad.image_url, platform);
      setResizedUrl(getImageUrl(result.image_url));
    } catch (err) {
      setFeedbackMessage(err.message);
    } finally {
      setResizing(false);
    }
  };

  const downloadImage = async (url, label) => {
    try {
      const res = await fetch(url);
      const blob = await res.blob();
      const blobUrl = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = blobUrl;
      anchor.download = `adzap-ad-${label}.png`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(blobUrl);
    } catch (err) {
      setFeedbackMessage(`Download failed: ${err.message}`);
    }
  };

  const sendFeedback = async (payload, successText) => {
    if (!ad.generation_id) return;
    setFeedbackBusy(true);
    setFeedbackMessage(null);
    try {
      await submitFeedback(ad.generation_id, payload);
      setFeedbackMessage(successText);
      await onFeedbackSaved?.();
    } catch (err) {
      setFeedbackMessage(err.message);
    } finally {
      setFeedbackBusy(false);
    }
  };

  return (
    <div className="ad-preview animate-in">
      <div className="preview-header">
        <div>
          <p className="section-label">Generated Advertisement</p>
          <h2 className="preview-title">Your Ad is Ready!</h2>
        </div>
        <div className="preview-header-actions">
          <button className="btn btn-secondary btn-sm" onClick={onRegenerate}>
            Regenerate
          </button>
          {adImageUrl && (
            <button className="btn btn-primary btn-sm" onClick={() => downloadImage(adImageUrl, ad.platform || 'original')}>
              Download
            </button>
          )}
        </div>
      </div>

      <div className="preview-tabs">
        <button className={`preview-tab ${activeTab === 'preview' ? 'active' : ''}`} onClick={() => setActiveTab('preview')}>
          Ad Preview
        </button>
        <button className={`preview-tab ${activeTab === 'resize' ? 'active' : ''}`} onClick={() => setActiveTab('resize')}>
          Platform Resize
        </button>
      </div>

      {activeTab === 'preview' && (
        <div className="preview-body">
          <div className="ad-copy-card glass-card">
            <div className="ad-copy-content">
              <div className="ad-copy-tag badge badge-purple">Headline</div>
              <h3 className="ad-headline">{ad.headline}</h3>
              <p className="ad-description">{ad.description}</p>
              <div className="ad-cta-row">
                <span className="ad-cta-badge">{ad.cta}</span>
                <span className="ad-platform badge badge-pink">{ad.platform}</span>
                {ad.mode && <span className="badge badge-green">{ad.mode}</span>}
              </div>

              {contactItems.length > 0 && (
                <div className="ad-contact-card">
                  <p className="ad-contact-title">Poster details</p>
                  <div className="ad-contact-list">
                    {contactItems.map((item) => (
                      <span key={item} className="ad-contact-item">{item}</span>
                    ))}
                  </div>
                </div>
              )}

              {ad.generation_id && (
                <div className="feedback-card">
                  <p className="ad-contact-title">Feedback agent</p>
                  <div className="feedback-actions">
                    <button type="button" className="btn btn-secondary btn-sm" disabled={feedbackBusy} onClick={() => sendFeedback({ liked: true }, 'Positive feedback saved.')}>
                      Helpful
                    </button>
                    <button type="button" className="btn btn-secondary btn-sm" disabled={feedbackBusy} onClick={() => sendFeedback({ liked: false }, 'Feedback saved. We will learn from it.')}>
                      Needs work
                    </button>
                    {[1, 2, 3, 4, 5].map((rating) => (
                      <button key={rating} type="button" className="rating-chip" disabled={feedbackBusy} onClick={() => sendFeedback({ rating }, `Rated ${rating}/5 and saved.`)}>
                        {rating}
                      </button>
                    ))}
                  </div>
                  {feedbackMessage && <p className="feedback-message">{feedbackMessage}</p>}
                </div>
              )}
            </div>
          </div>

          {sourceImageUrl && (
            <div className="ad-image-container glass-card">
              <p className="section-label ad-image-label">Original Upload</p>
              <img src={sourceImageUrl} alt="Original uploaded source" className="ad-image" />
            </div>
          )}

          {adImageUrl && (
            <div className="ad-image-container glass-card">
              <p className="section-label ad-image-label">Generated Ad Poster</p>
              <img src={adImageUrl} alt="Generated advertisement poster" className="ad-image" />
              <div className="ad-image-actions">
                <button className="btn btn-primary btn-sm" onClick={() => downloadImage(adImageUrl, 'original')}>
                  Download
                </button>
                <button className="btn btn-secondary btn-sm" onClick={onRegenerate}>
                  Regenerate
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
            {platforms.map((platform) => (
              <button
                key={platform.key}
                className={`platform-card glass-card ${activePlatform === platform.key ? 'selected' : ''}`}
                onClick={() => handleResize(platform.key)}
                disabled={resizing}
              >
                <span className="plat-icon">{platform.icon}</span>
                <span className="plat-label">{platform.label}</span>
                <span className="plat-size">{platform.size}</span>
                {activePlatform === platform.key && resizing && (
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
                Download {activePlatform} version
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
