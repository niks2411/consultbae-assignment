import React, { useEffect, useState } from 'react';
import { fetchSubmissions } from '../services/api';
import { UserCheck, UserX, Music, Clock, Activity, Zap, Volume2, ShieldAlert, RefreshCw } from 'lucide-react';

export function SubmissionsPage() {
  const [submissions, setSubmissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadSubmissions = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchSubmissions();
      if (data.success) {
        setSubmissions(data.submissions || []);
      } else {
        setError(data.error || 'Failed to load submissions.');
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Error fetching submissions.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSubmissions();
  }, []);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <div>
          <h2 className="card-title" style={{ marginBottom: 0 }}>Audio Submissions</h2>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
            All collected audio submissions with extracted technical metadata
          </p>
        </div>
        <button
          onClick={loadSubmissions}
          className="nav-button"
          style={{ border: '1px solid var(--border-color)', background: 'var(--bg-card)' }}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {loading && (
        <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
          Loading submissions...
        </div>
      )}

      {error && (
        <div className="alert alert-error">
          <ShieldAlert size={20} />
          <div>{error}</div>
        </div>
      )}

      {!loading && !error && submissions.length === 0 && (
        <div className="card" style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
          <Music size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
          <h3>No Audio Submissions Yet</h3>
          <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>
            Submit an audio file using the "New Submission" tab above to see extracted technical parameters.
          </p>
        </div>
      )}

      {!loading && submissions.length > 0 && (
        <div className="submissions-list">
          {submissions.map((sub) => (
            <div key={sub.id} className="submission-card">
              <div className="submission-header">
                <div>
                  <div className="user-meta-name">{sub.submitted_name}</div>
                  <div className="user-meta-phone">{sub.submitted_phone}</div>
                </div>
                <div>
                  {sub.person_id ? (
                    <span className="person-badge matched" title={`Matched Task 1 Person ID: ${sub.person_id}`}>
                      <UserCheck size={13} /> Matched (Task 1)
                    </span>
                  ) : (
                    <span className="person-badge unmatched" title="Phone/Name not found in Task 1 people database">
                      <UserX size={13} /> Unmatched Person
                    </span>
                  )}
                </div>
              </div>

              {/* Native HTML5 Audio Player */}
              <div className="audio-player-wrapper">
                <audio controls src={sub.audio_url} preload="metadata">
                  Your browser does not support the audio element.
                </audio>
              </div>

              {/* Metadata Grid displaying required parameters */}
              <div className="metrics-grid">
                <div className="metric-pill">
                  <div className="metric-label">
                    <Clock size={11} style={{ display: 'inline', marginRight: 3 }} /> Duration
                  </div>
                  <div className="metric-value">{sub.duration_seconds} s</div>
                </div>

                <div className="metric-pill">
                  <div className="metric-label">
                    <Activity size={11} style={{ display: 'inline', marginRight: 3 }} /> Sample Rate
                  </div>
                  <div className="metric-value">{sub.sample_rate_khz} kHz</div>
                </div>

                <div className="metric-pill">
                  <div className="metric-label">
                    <Zap size={11} style={{ display: 'inline', marginRight: 3 }} /> Bitrate
                  </div>
                  <div className="metric-value">
                    {sub.bitrate_kbps ? `${sub.bitrate_kbps} kbps` : 'VBR / Dynamic'}
                  </div>
                </div>

                <div className="metric-pill">
                  <div className="metric-label">
                    <Volume2 size={11} style={{ display: 'inline', marginRight: 3 }} /> Loudness
                  </div>
                  <div className="metric-value">
                    {sub.loudness_lufs} <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>LUFS / dB</span>
                  </div>
                </div>

                {sub.noise_quality_estimate && (
                  <div className="metric-pill" style={{ gridColumn: 'span 2' }}>
                    <div className="metric-label">Noise / Quality</div>
                    <div className="metric-value" style={{ fontSize: '0.85rem', color: '#60a5fa' }}>
                      {sub.noise_quality_estimate}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
