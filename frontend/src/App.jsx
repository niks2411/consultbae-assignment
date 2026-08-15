import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { SubmitPage } from './pages/SubmitPage';
import { SubmissionsPage } from './pages/SubmissionsPage';
import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('submit');

  return (
    <div className="app-container">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main>
        {activeTab === 'submit' && (
          <SubmitPage onSuccess={() => setActiveTab('submissions')} />
        )}
        {activeTab === 'submissions' && (
          <SubmissionsPage />
        )}
      </main>
    </div>
  );
}
