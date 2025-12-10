import React, { useState } from 'react';
import './App.css';
import ResumeUploader from './components/ResumeUploader';
import BatchScreener from './components/BatchScreener';
import Results from './components/Results';

function App() {
  const [activeTab, setActiveTab] = useState('single');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  return (
    <div className="App">
      <header className="App-header">
        <div className="header-content">
          <img src="/logo.png" alt="Logo" className="app-logo" />
          <div className="header-text">
            <h1>AI-Powered Resume Screener</h1>
            <p>Smart candidate matching with ML-powered analysis</p>
          </div>
        </div>
      </header>

      <div className="container">
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'single' ? 'active' : ''}`}
            onClick={() => setActiveTab('single')}
          >
            Single Resume
          </button>
          <button
            className={`tab ${activeTab === 'batch' ? 'active' : ''}`}
            onClick={() => setActiveTab('batch')}
          >
            Batch Screening
          </button>
        </div>

        <div className="content">
          {activeTab === 'single' ? (
            <ResumeUploader
              setResults={setResults}
              loading={loading}
              setLoading={setLoading}
            />
          ) : (
            <BatchScreener
              setResults={setResults}
              loading={loading}
              setLoading={setLoading}
            />
          )}

          {results && !loading && (
            <Results results={results} isBatch={activeTab === 'batch'} />
          )}
        </div>
      </div>

      <footer className="footer">
        <p>© 2025 AI Resume Screener | Built with React & Flask</p>
      </footer>
    </div>
  );
}

export default App;
