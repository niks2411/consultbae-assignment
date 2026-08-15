import React, { useState } from 'react';
import { Upload, Mic, FileAudio, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { AudioRecorder } from '../components/AudioRecorder';
import { uploadAudioSubmission } from '../services/api';

export function SubmitPage({ onSuccess }) {
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [audioSource, setAudioSource] = useState('upload'); // 'upload' | 'record'
  const [selectedFile, setSelectedFile] = useState(null);
  
  const [status, setStatus] = useState({ type: null, message: '', data: null });
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
      setStatus({ type: null, message: '', data: null });
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) {
      setStatus({ type: 'error', message: 'Please enter your name.' });
      return;
    }
    if (!phone.trim()) {
      setStatus({ type: 'error', message: 'Please enter your phone number.' });
      return;
    }
    if (!selectedFile) {
      setStatus({ type: 'error', message: 'Please upload an audio file or record audio.' });
      return;
    }

    setIsSubmitting(true);
    setStatus({ type: null, message: '', data: null });

    try {
      const formData = new FormData();
      formData.append('name', name.trim());
      formData.append('phone', phone.trim());
      formData.append('audio', selectedFile);

      const result = await uploadAudioSubmission(formData);

      if (result.success) {
        setStatus({
          type: 'success',
          message: 'Audio submitted and processed successfully!',
          data: result.submission
        });
        // Reset form
        setName('');
        setPhone('');
        setSelectedFile(null);
        if (onSuccess) onSuccess();
      } else {
        setStatus({ type: 'error', message: result.error || 'Failed to submit audio.' });
      }
    } catch (err) {
      const errMsg = err.response?.data?.error || err.message || 'An unexpected error occurred.';
      setStatus({ type: 'error', message: errMsg });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="card" style={{ maxWidth: '640px', margin: '0 auto' }}>
      <h2 className="card-title">Audio Submission</h2>
      <p className="card-subtitle">
        Enter your details and submit audio. We will automatically measure duration, sample rate, bitrate, and loudness.
      </p>

      {status.type === 'error' && (
        <div className="alert alert-error">
          <AlertCircle size={20} />
          <div>{status.message}</div>
        </div>
      )}

      {status.type === 'success' && status.data && (
        <div className="alert alert-success" style={{ flexDirection: 'column', gap: '0.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 700 }}>
            <CheckCircle2 size={20} /> {status.message}
          </div>
          <div style={{ fontSize: '0.85rem', color: '#a7f3d0' }}>
            Extracted Metrics: {status.data.duration_seconds}s | {status.data.sample_rate_khz} kHz | {status.data.bitrate_kbps ? `${status.data.bitrate_kbps} kbps` : 'VBR'} | {status.data.loudness_lufs} LUFS/dB
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Full Name</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. Jane Doe"
            value={name}
            onChange={(e) => setName(e.target.value)}
            disabled={isSubmitting}
            required
          />
        </div>

        <div className="form-group">
          <label className="form-label">Phone Number</label>
          <input
            type="tel"
            className="form-input"
            placeholder="e.g. +91 9876543210"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            disabled={isSubmitting}
            required
          />
        </div>

        <div className="form-group">
          <label className="form-label">Audio Source</label>
          <div className="audio-source-toggle">
            <div
              className={`toggle-option ${audioSource === 'upload' ? 'selected' : ''}`}
              onClick={() => { setAudioSource('upload'); setSelectedFile(null); }}
            >
              <Upload size={18} /> Upload Audio File
            </div>
            <div
              className={`toggle-option ${audioSource === 'record' ? 'selected' : ''}`}
              onClick={() => { setAudioSource('record'); setSelectedFile(null); }}
            >
              <Mic size={18} /> Record in Browser
            </div>
          </div>

          {audioSource === 'upload' ? (
            <div>
              <label className="dropzone">
                <input
                  type="file"
                  accept="audio/*,.mp3,.wav,.ogg,.m4a,.flac,.aac"
                  onChange={handleFileChange}
                  style={{ display: 'none' }}
                  disabled={isSubmitting}
                />
                <div className="dropzone-icon">
                  <FileAudio size={24} />
                </div>
                <div className="dropzone-text">
                  {selectedFile ? selectedFile.name : 'Click to select or drop audio file here'}
                </div>
                <div className="dropzone-subtext">
                  Supports MP3, WAV, M4A, OGG, FLAC, AAC
                </div>
              </label>

              {selectedFile && (
                <div className="file-info-badge">
                  <span>Selected: {selectedFile.name} ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)</span>
                </div>
              )}
            </div>
          ) : (
            <AudioRecorder onAudioRecorded={(file) => setSelectedFile(file)} />
          )}
        </div>

        <button type="submit" className="btn-primary" disabled={isSubmitting}>
          {isSubmitting ? (
            <>
              <Loader2 size={18} className="spin" /> Analyzing & Uploading Audio...
            </>
          ) : (
            'Submit Audio & Processing'
          )}
        </button>
      </form>
    </div>
  );
}
