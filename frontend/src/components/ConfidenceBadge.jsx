export default function ConfidenceBadge({ score }) {
  const pct = Math.round(score * 100);
  let level, label;

  if (pct >= 70) {
    level = 'high';
    label = 'High Confidence';
  } else if (pct >= 45) {
    level = 'medium';
    label = 'Moderate';
  } else {
    level = 'low';
    label = 'Low Confidence';
  }

  return (
    <div className="confidence-badge">
      <div
        className={`confidence-circle confidence-${level}`}
        style={{ '--confidence-pct': pct }}
      >
        {pct}%
      </div>
      <span className="confidence-label">{label}</span>
    </div>
  );
}
