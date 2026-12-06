import { useRef, useState } from 'react';
import {
  AlertCircleIcon,
  CloseIcon,
  FileCodeIcon,
  PlayIcon,
  UploadCloudIcon,
} from './Icons';
import './FileUploadZone.css';

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function isValidPythonFile(file) {
  if (!file || typeof file.name !== 'string') return false;
  return file.name.trim().toLowerCase().endsWith('.py');
}

export function FileUploadZone({
  selectedFile,
  onFileSelect,
  onFileRemove,
  onGenerate,
  isRunning,
}) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [validationError, setValidationError] = useState('');

  const handleCandidateFile = (file) => {
    if (!file) return;

    if (!isValidPythonFile(file)) {
      setValidationError(
        `Invalid file format "${file.name}". Please upload a valid Python (.py) file.`
      );
      return;
    }

    setValidationError('');
    onFileSelect(file);
  };

  const handleInputChange = (event) => {
    const file = event.target.files?.[0];
    handleCandidateFile(file);
    event.target.value = '';
  };

  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
    if (!isRunning) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);

    if (isRunning) return;

    const files = event.dataTransfer?.files;
    if (!files || files.length === 0) return;

    if (files.length > 1) {
      setValidationError('Please upload one Python (.py) file at a time.');
      return;
    }

    handleCandidateFile(files[0]);
  };

  const openFileBrowser = () => {
    if (!isRunning) {
      inputRef.current?.click();
    }
  };

  const handleRemove = () => {
    setValidationError('');
    onFileRemove();
  };

  return (
    <section id="upload" className="section-card upload-card animate-in">
      <input
        ref={inputRef}
        type="file"
        accept=".py"
        className="file-input-hidden"
        onChange={handleInputChange}
        aria-label="Select a Python file"
      />

      <div
        className={`dropzone ${isDragging ? 'is-dragging' : ''} ${
          isRunning ? 'is-disabled' : ''
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={openFileBrowser}
        role="button"
        tabIndex={isRunning ? -1 : 0}
        onKeyDown={(e) => {
          if ((e.key === 'Enter' || e.key === ' ') && !isRunning) {
            e.preventDefault();
            openFileBrowser();
          }
        }}
        aria-label="Drag and drop your Python file here or browse files"
      >
        <div className="dropzone-icon">
          <UploadCloudIcon size={26} />
        </div>

        <div>
          <p className="dropzone-title">
            {isDragging
              ? 'Drop your Python file here'
              : 'Drag & drop your Python file here'}
          </p>
          <p className="dropzone-subtitle">
            Accepts <code>.py</code> source files only
          </p>
        </div>

        <button
          type="button"
          className="btn btn-secondary"
          disabled={isRunning}
          onClick={(e) => {
            e.stopPropagation();
            openFileBrowser();
          }}
        >
          Browse Files
        </button>
      </div>

      {validationError && (
        <div className="upload-error" role="alert">
          <span className="upload-error-icon">
            <AlertCircleIcon size={18} />
          </span>
          <span>{validationError}</span>
        </div>
      )}

      {selectedFile && (
        <div className="selected-file-box animate-in">
          <div className="selected-file-info">
            <div className="selected-file-icon">
              <FileCodeIcon size={20} />
            </div>
            <div className="selected-file-meta">
              <span className="selected-file-name" title={selectedFile.name}>
                {selectedFile.name}
              </span>
              <span className="selected-file-size">
                Python source file &middot; {formatFileSize(selectedFile.size)}
              </span>
            </div>
          </div>

          <div className="selected-file-actions">
            <button
              type="button"
              className="remove-file-btn"
              onClick={openFileBrowser}
              disabled={isRunning}
            >
              Change
            </button>
            <button
              type="button"
              className="remove-file-btn"
              onClick={handleRemove}
              disabled={isRunning}
              aria-label={`Remove ${selectedFile.name}`}
            >
              <CloseIcon size={14} />
              <span>Remove</span>
            </button>
          </div>
        </div>
      )}

      <div className="upload-footer">
        <span className="upload-hint">
          {selectedFile
            ? 'Ready to launch AI test generation and mutation evaluation.'
            : 'Select a .py file to enable test generation.'}
        </span>

        <button
          type="button"
          className="btn btn-primary generate-btn"
          onClick={onGenerate}
          disabled={!selectedFile || isRunning}
        >
          {isRunning ? (
            <>
              <span className="btn-spinner" aria-hidden="true" />
              <span>Generating...</span>
            </>
          ) : (
            <>
              <PlayIcon size={16} />
              <span>Generate Tests</span>
            </>
          )}
        </button>
      </div>
    </section>
  );
}
