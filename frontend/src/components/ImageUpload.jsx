import { useState, useRef } from 'react';
import './ImageUpload.css';

export default function ImageUpload({ onSubmit, loading }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef();

  const handleFile = (f) => {
    if (!f || !f.type.startsWith('image/')) return;
    setFile(f);
    const url = URL.createObjectURL(f);
    setPreview(url);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    handleFile(f);
  };

  const onInputChange = (e) => handleFile(e.target.files[0]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (file && !loading) onSubmit(file);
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
          YOLO detects objects · BLIP generates a caption · Gemini writes the ad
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
          <div className="drop-icon">📁</div>
          <p className="drop-text">Drag & drop your image here</p>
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
              <span className="badge badge-green">✓ Ready to analyze</span>
              <p className="preview-name">{file?.name}</p>
            </div>
            <button type="button" className="btn btn-secondary btn-sm" onClick={clearFile}>
              ✕ Remove
            </button>
          </div>
        </div>
      )}

      <div className="pipeline-visual">
        <div className="pipeline-step">
          <span className="pip-icon">👁️</span>
          <span>YOLO detects objects</span>
        </div>
        <span className="pip-arrow">→</span>
        <div className="pipeline-step">
          <span className="pip-icon">💬</span>
          <span>BLIP captions scene</span>
        </div>
        <span className="pip-arrow">→</span>
        <div className="pipeline-step">
          <span className="pip-icon">✨</span>
          <span>Gemini writes ad</span>
        </div>
      </div>

      <button
        type="submit"
        className="btn btn-primary btn-lg submit-btn"
        disabled={!file || loading}
      >
        {loading ? (
          <><span className="spinner" /> Analyzing Image...</>
        ) : (
          <>🔍 Detect & Generate Ad</>
        )}
      </button>
    </form>
  );
}
