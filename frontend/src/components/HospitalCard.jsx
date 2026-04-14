export default function HospitalCard({ hospital, rank }) {
  const renderStars = (rating) => {
    const stars = [];
    const full = Math.floor(rating);
    const half = rating % 1 >= 0.5;
    for (let i = 0; i < 5; i++) {
      if (i < full) {
        stars.push(<span key={i} className="star">★</span>);
      } else if (i === full && half) {
        stars.push(<span key={i} className="star">★</span>);
      } else {
        stars.push(<span key={i} className="star empty">★</span>);
      }
    }
    return stars;
  };

  const priceClass = `price-${hospital.price_category}`;

  return (
    <div className={`hospital-card ${rank === 1 ? 'rank-1' : ''}`} id={`hospital-card-${hospital.id}`}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 4 }}>
        <h3 className="hospital-name">{hospital.name}</h3>
        <span className={`hospital-price-badge ${priceClass}`}>
          {hospital.price_category}
        </span>
      </div>

      <p className="hospital-location">
        📍 {hospital.city}, {hospital.state} • {hospital.distance_km} km away
        {hospital.accreditation && <> • 🏅 {hospital.accreditation}</>}
      </p>

      <div className="hospital-stats">
        <div className="hospital-stat">
          <div className="stat-label">Rating</div>
          <div className="stat-value">
            <div className="hospital-rating">
              {renderStars(hospital.rating)}
              <span style={{ marginLeft: 4, fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                {hospital.rating}
              </span>
            </div>
          </div>
        </div>
        <div className="hospital-stat">
          <div className="stat-label">Est. Cost</div>
          <div className="stat-value cost">{hospital.estimated_cost_range}</div>
        </div>
        <div className="hospital-stat">
          <div className="stat-label">Match Score</div>
          <div className="stat-value">{Math.round(hospital.score * 100)}%</div>
        </div>
        <div className="hospital-stat">
          <div className="stat-label">Distance</div>
          <div className="stat-value">{hospital.distance_km} km</div>
        </div>
      </div>

      <div className="hospital-score-bar">
        <div
          className="hospital-score-fill"
          style={{ width: `${hospital.score * 100}%` }}
        />
      </div>

      <p className="hospital-strengths">
        💪 {hospital.strengths}
      </p>
    </div>
  );
}
