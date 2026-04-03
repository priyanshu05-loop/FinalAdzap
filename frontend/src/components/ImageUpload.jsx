import { useRef, useState } from 'react';
import './ImageUpload.css';

const PLATFORMS = ['instagram', 'facebook', 'linkedin', 'whatsapp', 'olx'];

export default function ImageUpload({ onSubmit, loading, onAssist, assistantState }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [address, setAddress] = useState('');
  const [website, setWebsite] = useState('');
  const [platform, setPlatform] = useState('olx');
  const inputRef = useRef();

  const handleFile = (nextFile) => {
    if (!nextFile || !nextFile.type.startsWith('image/')) return;
    setFile(nextFile);
    setPreview(URL.createObjectURL(nextFile));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (file && !loading) {
      onSubmit(
        file,
        {
          email: email.trim() || null,
          phone: phone.trim() || null,
          address: address.trim() || null,
          website: website.trim() || null,
        },
        platform
      );
    }
  };

  return (
    <form className="image-upload-form glass-card animate-in" onSubmit={handleSubmit}>
      <div className="form-header">
        <p className="section-label">Image Upload</p>
        <h2 className="form-title">Upload a product or scene image</h2>
        <p className="form-subtitle">
          Real product photo ko hero rakhenge and ad ko cleaner listing-style feel dene ki koshish karenge.
        </p>
      </div>

      {!preview ? (
        <div
          className={`drop-zone ${dragging ? 'dragging' : ''}`}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            handleFile(e.dataTransfer.files[0]);
          }}
          onClick={() => inputRef.current?.click()}
        >
          <div className="drop-icon">P</div>
          <p className="drop-text">Drag and drop your image here</p>
          <p className="drop-sub">or <span className="drop-link">click to browse</span></p>
          <p className="drop-hint">Supports JPG, PNG, WebP</p>
          <input ref={inputRef} type="file" accept="image/*" className="file-input" onChange={(e) => handleFile(e.target.files[0])} />
        </div>
      ) : (
        <div className="preview-container">
          <img src={preview} alt="Uploaded preview" className="image-preview" />
          <div className="preview-overlay">
            <div className="preview-info">
              <span className="badge badge-green">Ready to analyze</span>
              <p className="preview-name">{file?.name}</p>
            </div>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => { setFile(null); setPreview(null); }}>
              Remove
            </button>
          </div>
        </div>
      )}

      <div className="platform-picker">
        <p className="contact-fields-label">Generate first for which platform?</p>
        <div className="platform-chip-row">
          {PLATFORMS.map((item) => (
            <button
              key={item}
              type="button"
              className={`platform-chip ${platform === item ? 'active' : ''}`}
              onClick={() => setPlatform(item)}
            >
              {item.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      <div className="contact-fields">
        <p className="contact-fields-label">Contact details (optional - printed only if you fill them)</p>

        <div className="contact-row">
          <div className="contact-input-wrap">
            <span className="contact-icon">@</span>
            <input type="email" className="contact-input" placeholder="company@email.com" value={email} onChange={(e) => setEmail(e.target.value)} />
          </div>

          <div className="contact-input-wrap">
            <span className="contact-icon">#</span>
            <input type="tel" className="contact-input" placeholder="+91 98765 43210" value={phone} onChange={(e) => setPhone(e.target.value)} />
          </div>
        </div>

        <div className="contact-row">
          <div className="contact-input-wrap contact-input-wrap-wide">
            <span className="contact-icon">+</span>
            <input type="text" className="contact-input" placeholder="Store address / branch address" value={address} onChange={(e) => setAddress(e.target.value)} />
          </div>
        </div>

        <div className="contact-row">
          <div className="contact-input-wrap contact-input-wrap-wide">
            <span className="contact-icon">w</span>
            <input type="text" className="contact-input" placeholder="www.yourbrand.com" value={website} onChange={(e) => setWebsite(e.target.value)} />
          </div>
        </div>
      </div>

      <div className="pipeline-visual">
        <div className="pipeline-step">
          <span className="pip-icon">1</span>
          <span>We read the main subject</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">2</span>
          <span>We preserve the product photo</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">3</span>
          <span>We shape ad copy per platform</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">4</span>
          <span>AdZap builds a cleaner final layout</span>
        </div>
      </div>

      <div className="form-actions-row">
        <button
          type="button"
          className="btn btn-secondary btn-lg submit-btn secondary-submit"
          disabled={!file || assistantState?.loading || loading}
          onClick={() => onAssist?.(`${file?.name || 'uploaded product image'} for ${platform}`, 'image')}
        >
          {assistantState?.loading ? 'Thinking...' : 'Ask AI Assistant'}
        </button>
        <button type="submit" className="btn btn-primary btn-lg submit-btn" disabled={!file || loading}>
          {loading ? (
            <><span className="spinner" /> Building Ad Poster...</>
          ) : (
            <>Generate Ad</>
          )}
        </button>
      </div>
    </form>
  );
}
