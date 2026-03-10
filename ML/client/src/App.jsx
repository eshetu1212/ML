import React, { useState } from 'react';
import TextInput from './components/TextInput';
import FileUpload from './components/FileUpload';
import YouTubeInput from './components/YouTubeInput';

const TABS = [
  { id: 'text', label: 'Text Input', icon: '✏️' },
  { id: 'file', label: 'File Upload', icon: '📁' },
  { id: 'youtube', label: 'YouTube', icon: '🎬' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('text');

  return (
    <>
      <header className="app-header">
        <h1>Amharic Text Processor</h1>
        <p>Tokenize, stem, and analyze Amharic & English text with ease</p>
      </header>

      <nav className="tab-nav">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
          >
            <span className="icon">{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </nav>

      <main className="main-container">
        {activeTab === 'text' && <TextInput />}
        {activeTab === 'file' && <FileUpload />}
        {activeTab === 'youtube' && <YouTubeInput />}
      </main>
    </>
  );
}
