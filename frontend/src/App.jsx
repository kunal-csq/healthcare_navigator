import { useState } from 'react';
import './index.css';
import ChatInput from './components/ChatInput';
import ResultsDashboard from './components/ResultsDashboard';
import { navigateQuery } from './api';

function App() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [loadingStep, setLoadingStep] = useState(0);

  const handleSubmit = async (query) => {
    setIsLoading(true);
    setError(null);
    setResult(null);
    setLoadingStep(0);

    // Simulate step progression for UX
    const stepTimers = [
      setTimeout(() => setLoadingStep(1), 400),
      setTimeout(() => setLoadingStep(2), 900),
      setTimeout(() => setLoadingStep(3), 1400),
    ];

    try {
      console.log('[Navigator] Sending query:', query);
      const data = await navigateQuery(query);
      console.log('[Navigator] Got result:', data?.condition, '| Hospitals:', data?.hospitals?.length);
      setResult(data);
    } catch (err) {
      console.error('[Navigator] Error:', err);
      setError(err.message || 'Something went wrong. Please try again.');
    } finally {
      setIsLoading(false);
      stepTimers.forEach(clearTimeout);
    }
  };

  return (
    <div className="app-wrapper">
      {/* Header */}
      <header className="app-header">
        <h1>🏥 Healthcare Navigator</h1>
        <p className="subtitle">
          AI-Powered Healthcare Navigator & Cost Estimator for India
        </p>
        <div className="header-badge">
          <span className="dot" />
          Decision Intelligence System • Mock Data
        </div>
      </header>

      {/* Chat Input */}
      <ChatInput onSubmit={handleSubmit} isLoading={isLoading} />

      {/* Loading State */}
      {isLoading && (
        <div className="loading-container">
          <div className="loading-pulse" />
          <p className="loading-text">Analyzing your health query...</p>
          <div className="loading-steps">
            <span className={`loading-step ${loadingStep >= 0 ? 'active' : ''}`}>
              <span className="step-dot" /> Parsing symptoms
            </span>
            <span className={`loading-step ${loadingStep >= 1 ? 'active' : ''}`}>
              <span className="step-dot" /> Mapping condition
            </span>
            <span className={`loading-step ${loadingStep >= 2 ? 'active' : ''}`}>
              <span className="step-dot" /> Ranking hospitals
            </span>
            <span className={`loading-step ${loadingStep >= 3 ? 'active' : ''}`}>
              <span className="step-dot" /> Estimating costs
            </span>
          </div>
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="disclaimer-banner" style={{ marginTop: 20 }}>
          <span className="disclaimer-icon">❌</span>
          <p className="disclaimer-text">
            <strong>Error:</strong> {error}
          </p>
        </div>
      )}

      {/* Results */}
      {!isLoading && result && <ResultsDashboard data={result} />}

      {/* Empty State */}
      {!isLoading && !result && !error && (
        <div className="empty-state">
          <div className="empty-icon">🩺</div>
          <h3>Describe your health concern</h3>
          <p>
            Enter symptoms, conditions, or procedures above. Our AI will identify the probable
            condition, recommend hospitals, and estimate costs across India.
          </p>
        </div>
      )}

      {/* Footer */}
      <footer className="app-footer">
        <p>
          Healthcare Navigator v1.0 • AI-Powered Decision Intelligence • Mock Data Only •
          Not Medical Advice
        </p>
      </footer>
    </div>
  );
}

export default App;
