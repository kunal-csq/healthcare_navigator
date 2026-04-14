import { useState, useRef } from 'react';

const SAMPLE_QUERIES = [
  'chest pain while walking',
  'knee replacement under 3 lakh in Nagpur',
  'kidney stone severe pain in Mumbai',
  'cataract surgery for 70 year old with diabetes in Delhi',
  'back pain and sciatica in Bangalore',
  'appendix pain nausea vomiting',
  'hernia repair affordable hospital in Pune',
  'heart attack treatment in Hyderabad budget 5 lakh',
];

export default function ChatInput({ onSubmit, isLoading }) {
  const [query, setQuery] = useState('');
  const inputRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSubmit(query.trim());
    }
  };

  const handleSampleClick = (sample) => {
    setQuery(sample);
    if (!isLoading) {
      onSubmit(sample);
    }
  };

  return (
    <section className="chat-section">
      <div className="chat-container">
        <form onSubmit={handleSubmit}>
          <div className="chat-input-wrapper">
            <input
              ref={inputRef}
              id="health-query-input"
              type="text"
              className="chat-input"
              placeholder="Describe your symptoms or condition... e.g., 'chest pain while walking' or 'knee replacement in Nagpur'"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              disabled={isLoading}
              autoComplete="off"
              autoFocus
            />
            <button
              id="submit-query-btn"
              type="submit"
              className="chat-submit-btn"
              disabled={!query.trim() || isLoading}
            >
              {isLoading ? (
                <>
                  <span className="spinner" />
                  Analyzing...
                </>
              ) : (
                <>🔍 Navigate</>
              )}
            </button>
          </div>
        </form>

        <div className="sample-queries">
          <span className="label">Try these queries:</span>
          {SAMPLE_QUERIES.map((sample, idx) => (
            <button
              key={idx}
              className="sample-query-btn"
              onClick={() => handleSampleClick(sample)}
              disabled={isLoading}
              type="button"
            >
              {sample}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
