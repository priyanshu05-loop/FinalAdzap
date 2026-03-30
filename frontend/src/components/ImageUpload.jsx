import { useState, useRef } from 'react';
import './ImageUpload.css';

export default function ImageUpload({ onSubmit, loading }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [address, setAddress] = useState('');
  const [website, setWebsite] = useState('');
  const inputRef = useRef();

  const handleFile = (nextFile) => {
    if (!nextFile || !nextFile.type.startsWith('image/')) return;
    setFile(nextFile);
    const url = URL.createObjectURL(nextFile);
    setPreview(url);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    handleFile(droppedFile);
  };

  const onInputChange = (e) => handleFile(e.target.files[0]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (file && !loading) {
      onSubmit(file, {
        email: email.trim() || null,
        phone: phone.trim() || null,
        address: address.trim() || null,
        website: website.trim() || null,
      });
    }
  };

  const clearFile = () => {
    setFile(null);
    setPreview(null);
  };

  return (
    <form className="image-upload-form glass-card animate-in" onSubmit={handleSubmit}>
      <div className="form-header">
        <p className="section-label">Image Upload</p>
        <h2 className="form-title">Upload a product or scene image</h2>
        <p className="form-subtitle">
          We keep your photo, generate ad copy, and place the text around the subject.
        </p>
      </div>

      {!preview ? (
        <div
          className={`drop-zone ${dragging ? 'dragging' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          onClick={() => inputRef.current?.click()}
        >
          <div className="drop-icon">P</div>
          <p className="drop-text">Drag and drop your image here</p>
          <p className="drop-sub">or <span className="drop-link">click to browse</span></p>
          <p className="drop-hint">Supports JPG, PNG, WebP</p>
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            className="file-input"
            onChange={onInputChange}
          />
        </div>
      ) : (
        <div className="preview-container">
          <img src={preview} alt="Uploaded preview" className="image-preview" />
          <div className="preview-overlay">
            <div className="preview-info">
              <span className="badge badge-green">Ready to analyze</span>
              <p className="preview-name">{file?.name}</p>
            </div>
            <button type="button" className="btn btn-secondary btn-sm" onClick={clearFile}>
              Remove
            </button>
          </div>
        </div>
      )}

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

      <div className="pipeline-visual">
        <div className="pipeline-step">
          <span className="pip-icon">1</span>
          <span>We read the main subject</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">2</span>
          <span>We understand the scene mood</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">3</span>
          <span>We shape your ad message</span>
        </div>
        <span className="pip-arrow">-&gt;</span>
        <div className="pipeline-step">
          <span className="pip-icon">4</span>
          <span>AdZap builds the poster on your photo</span>
        </div>
      </div>

      <button
        type="submit"
        className="btn btn-primary btn-lg submit-btn"
        disabled={!file || loading}
      >
        {loading ? (
          <><span className="spinner" /> Building Ad Poster...</>
        ) : (
          <>Detect and Generate Ad</>
        )}
      </button>
    </form>
  );
}
