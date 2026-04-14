export default function Disclaimer({ text }) {
  return (
    <div className="disclaimer-banner" id="ai-disclaimer">
      <span className="disclaimer-icon">⚠️</span>
      <p className="disclaimer-text">
        <strong>Important Disclaimer:</strong> {text}
      </p>
    </div>
  );
}
