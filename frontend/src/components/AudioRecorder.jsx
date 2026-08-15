import React, { useState, useRef } from 'react';
import { Mic, Square, Check, RefreshCw } from 'lucide-react';

export function AudioRecorder({ onAudioRecorded }) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordedBlob, setRecordedBlob] = useState(null);
  const [recordingTime, setRecordingTime] = useState(0);
  const [audioUrl, setAudioUrl] = useState(null);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        const url = URL.createObjectURL(blob);
        const file = new File([blob], `recording_${Date.now()}.webm`, { type: 'audio/webm' });
        
        setRecordedBlob(blob);
        setAudioUrl(url);
        onAudioRecorded(file);
      };

      mediaRecorderRef.current.start(100);
      setIsRecording(true);
      setRecordingTime(0);

      timerRef.current = setInterval(() => {
        setRecordingTime((prev) => prev + 1);
      }, 1000);
    } catch (err) {
      alert('Microphone access denied or not supported by browser.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach((track) => track.stop());
      setIsRecording(false);
      clearInterval(timerRef.current);
    }
  };

  const resetRecording = () => {
    setRecordedBlob(null);
    setAudioUrl(null);
    setRecordingTime(0);
    onAudioRecorded(null);
  };

  const formatTime = (secs) => {
    const mins = Math.floor(secs / 60);
    const remainingSecs = secs % 60;
    return `${mins.toString().padStart(2, '0')}:${remainingSecs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="recorder-box">
      {!audioUrl ? (
        <>
          <button
            type="button"
            className={`record-btn ${isRecording ? 'recording' : ''}`}
            onClick={isRecording ? stopRecording : startRecording}
          >
            {isRecording ? <Square size={24} /> : <Mic size={28} />}
          </button>

          <div style={{ fontWeight: 600, fontSize: '0.95rem', color: isRecording ? '#ef4444' : 'var(--text-muted)' }}>
            {isRecording ? `Recording... (${formatTime(recordingTime)})` : 'Click microphone to start recording'}
          </div>
        </>
      ) : (
        <div>
          <div className="file-info-badge" style={{ marginBottom: '1rem' }}>
            <span><Check size={16} style={{ display: 'inline', marginRight: 4 }} /> Audio recorded successfully ({formatTime(recordingTime)})</span>
            <button type="button" onClick={resetRecording} style={{ background: 'none', border: 'none', color: '#f87171', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4 }}>
              <RefreshCw size={14} /> Re-record
            </button>
          </div>
          <audio controls src={audioUrl} style={{ width: '100%' }} />
        </div>
      )}
    </div>
  );
}
