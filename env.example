import React, { useState } from 'react';
import { Header } from './components/Header';
import { SampleLoader } from './components/SampleLoader';
import { InputPanel } from './components/InputPanel';
import { HowItWorks } from './components/HowItWorks';
import { ResultsPanel } from './components/ResultsPanel';
import { useAnalyse } from './hooks/useAnalyse';

import './App.css';

const App: React.FC = () => {
  const [text, setText] = useState('');
  const { result, isLoading, error, latencyMs, analyse } = useAnalyse();

  const handleSampleLoad = (sampleText: string) => setText(sampleText);
  const handleAnalyse = () => analyse(text);

  return (
    <div className="app-shell">
      <Header />
      <main className="app-main">
        <section className="app-pane app-pane--left">
          <SampleLoader onLoad={handleSampleLoad} disabled={isLoading} />
          <InputPanel
            text={text}
            onChange={setText}
            onAnalyse={handleAnalyse}
            isLoading={isLoading}
          />
          <HowItWorks />
        </section>

        <section className="app-pane app-pane--right">
          {!result && !isLoading && !error && (
            <div className="empty-state" role="status">
              <span className="empty-state__icon" aria-hidden="true">⌁</span>
              <p>Paste a receipt and hit <strong>Analyse</strong> to see the structured output.</p>
            </div>
          )}
          {isLoading && (
            <div className="loading-spinner" role="status" aria-live="polite">
              <span className="spinner" aria-hidden="true" />
              <p>Calling Claude · extracting fields · enforcing policy…</p>
            </div>
          )}
          {error && !isLoading && (
            <div className="error-banner" role="alert" data-testid="error-banner">
              <strong>Analysis failed.</strong>
              <p>{error}</p>
            </div>
          )}
          {result && !isLoading && !error && (
            <ResultsPanel data={result} latencyMs={latencyMs} />
          )}
        </section>
      </main>
      <footer className="app-footer">
        <span>ExpenseIntel · Phase 1 · Concept demo for Tenzing PE</span>
        <span>API: <code>POST /api/analyse</code></span>
      </footer>
    </div>
  );
};

export default App;
