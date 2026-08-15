import React from 'react';
import { Mic, ListFilter, AudioWaveform } from 'lucide-react';

export function Navbar({ activeTab, setActiveTab }) {
  return (
    <header className="app-header">
      <div className="brand">
        <div className="brand-icon">
          <AudioWaveform size={24} />
        </div>
        <div>
          <div className="brand-title">ConsultBae Audio</div>
          <div className="brand-subtitle">Task 3 Mini Audio Collection App</div>
        </div>
      </div>

      <nav className="nav-tabs">
        <button
          className={`nav-button ${activeTab === 'submit' ? 'active' : ''}`}
          onClick={() => setActiveTab('submit')}
        >
          <Mic size={16} />
          New Submission
        </button>
        <button
          className={`nav-button ${activeTab === 'submissions' ? 'active' : ''}`}
          onClick={() => setActiveTab('submissions')}
        >
          <ListFilter size={16} />
          Submissions List
        </button>
      </nav>
    </header>
  );
}
