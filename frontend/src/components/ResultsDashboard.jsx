import ConfidenceBadge from './ConfidenceBadge';
import HospitalCard from './HospitalCard';
import CostBreakdown from './CostBreakdown';
import Disclaimer from './Disclaimer';

export default function ResultsDashboard({ data }) {
  if (!data) return null;

  const parsed = data.parsed_input || {};

  return (
    <section className="results-section" id="results-dashboard">
      {/* Parsed Input Tags */}
      <div className="parsed-info">
        {parsed.detected_symptoms && (
          <span className="parsed-tag">
            <span className="tag-label">Symptoms:</span>
            <span className="tag-value">{parsed.detected_symptoms}</span>
          </span>
        )}
        {parsed.detected_location && (
          <span className="parsed-tag">
            <span className="tag-label">📍 Location:</span>
            <span className="tag-value">{parsed.detected_location}</span>
          </span>
        )}
        {parsed.detected_budget && (
          <span className="parsed-tag">
            <span className="tag-label">💰 Budget:</span>
            <span className="tag-value">₹{parsed.detected_budget.toLocaleString('en-IN')}</span>
          </span>
        )}
        {parsed.detected_age && (
          <span className="parsed-tag">
            <span className="tag-label">🎂 Age:</span>
            <span className="tag-value">{parsed.detected_age} years</span>
          </span>
        )}
        {parsed.detected_comorbidities?.length > 0 && (
          <span className="parsed-tag">
            <span className="tag-label">⚕️ Conditions:</span>
            <span className="tag-value">{parsed.detected_comorbidities.join(', ')}</span>
          </span>
        )}
      </div>

      {/* Condition Card */}
      <div className="condition-card" id="condition-card">
        <div className="condition-header">
          <div className="condition-info">
            <h2>{data.condition}</h2>
            <span className="condition-icd">ICD-10: {data.icd_code}</span>
            <p className="condition-description">{data.procedure_description}</p>
            <div className="condition-meta">
              <span className={`meta-chip severity-${data.severity}`}>
                {data.severity === 'critical' && '🔴'}
                {data.severity === 'high' && '🟠'}
                {data.severity === 'medium' && '🟡'}
                {data.severity === 'low' && '🟢'}
                {' '}{data.severity.charAt(0).toUpperCase() + data.severity.slice(1)} Severity
              </span>
              <span className="meta-chip">
                🏥 {data.recommended_procedure}
              </span>
              {parsed.matched_keywords?.length > 0 && (
                <span className="meta-chip">
                  🎯 Matched: {parsed.matched_keywords.slice(0, 3).join(', ')}
                </span>
              )}
            </div>
          </div>
          <ConfidenceBadge score={data.confidence_score} />
        </div>
      </div>

      {/* Hospital Recommendations */}
      <h3 className="section-title">
        <span className="icon">🏥</span> Recommended Hospitals
        <span style={{ 
          fontSize: '0.75rem', 
          color: 'var(--text-muted)', 
          fontWeight: 400,
          marginLeft: 'auto' 
        }}>
          Ranked by specialization, rating, affordability & distance
        </span>
      </h3>
      <div className="hospitals-grid">
        {data.hospitals.map((hospital, idx) => (
          <HospitalCard key={hospital.id} hospital={hospital} rank={idx + 1} />
        ))}
      </div>

      {/* Cost Breakdown */}
      <h3 className="section-title">
        <span className="icon">💰</span> Cost Estimation
      </h3>
      <CostBreakdown costData={data.cost_breakdown} />

      {/* Disclaimer */}
      <Disclaimer text={data.disclaimer} />
    </section>
  );
}
