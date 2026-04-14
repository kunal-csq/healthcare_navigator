import { Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(ArcElement, Tooltip, Legend);

const COST_COLORS = [
  '#6366f1', // procedure - indigo
  '#8b5cf6', // doctor fees - violet
  '#3b82f6', // hospital stay - blue
  '#06b6d4', // diagnostics - cyan
  '#10b981', // medicines - green
  '#f59e0b', // contingency - amber
];

const COST_LABELS = {
  procedure_cost: 'Procedure Cost',
  doctor_fees: 'Doctor/Surgeon Fees',
  hospital_stay: 'Hospital Stay',
  diagnostics: 'Diagnostics & Tests',
  medicines: 'Medicines',
  contingency: 'Contingency Buffer',
};

export default function CostBreakdown({ costData }) {
  if (!costData) return null;

  const items = [
    { key: 'procedure_cost', value: costData.procedure_cost },
    { key: 'doctor_fees', value: costData.doctor_fees },
    { key: 'hospital_stay', value: costData.hospital_stay },
    { key: 'diagnostics', value: costData.diagnostics },
    { key: 'medicines', value: costData.medicines },
    { key: 'contingency', value: costData.contingency },
  ];

  const chartData = {
    labels: items.map((i) => COST_LABELS[i.key]),
    datasets: [
      {
        data: items.map((i) => i.value),
        backgroundColor: COST_COLORS,
        borderColor: 'rgba(11, 15, 26, 0.8)',
        borderWidth: 2,
        hoverOffset: 8,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: true,
    cutout: '60%',
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(30, 41, 59, 0.95)',
        titleFont: { family: 'Inter', size: 13 },
        bodyFont: { family: 'JetBrains Mono', size: 12 },
        borderColor: 'rgba(99, 102, 241, 0.3)',
        borderWidth: 1,
        cornerRadius: 8,
        padding: 12,
        callbacks: {
          label: (ctx) => ` ₹${ctx.raw.toLocaleString('en-IN')}`,
        },
      },
    },
  };

  const formatCurrency = (val) => `₹${val.toLocaleString('en-IN')}`;
  const adjustments = costData.adjustments || {};

  return (
    <div className="cost-section" id="cost-breakdown-section">
      {/* Chart */}
      <div className="cost-chart-container">
        <h3 className="section-title">
          <span className="icon">📊</span> Cost Distribution
        </h3>
        <div style={{ maxWidth: 280, margin: '0 auto' }}>
          <Doughnut data={chartData} options={chartOptions} />
        </div>
        <div className="cost-total" style={{ marginTop: 20 }}>
          <span className="total-label">Total Estimated</span>
          <span className="total-value">{formatCurrency(costData.total_estimated)}</span>
        </div>
        <div className="cost-range">
          Expected range: {costData.cost_range}
        </div>
      </div>

      {/* Detailed Breakdown */}
      <div className="cost-details-container">
        <h3 className="section-title">
          <span className="icon">📋</span> Detailed Breakdown
        </h3>

        {items.map((item, idx) => (
          <div className="cost-item" key={item.key}>
            <span className="cost-item-label">
              <span
                className="cost-item-dot"
                style={{ background: COST_COLORS[idx] }}
              />
              {COST_LABELS[item.key]}
              {item.key === 'hospital_stay' && costData.hospital_stay_days && (
                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginLeft: 4 }}>
                  ({costData.hospital_stay_days} days × {formatCurrency(costData.daily_room_cost)}/day)
                </span>
              )}
            </span>
            <span className="cost-item-value">{formatCurrency(item.value)}</span>
          </div>
        ))}

        <div className="cost-total">
          <span className="total-label">Total Estimated</span>
          <span className="total-value">{formatCurrency(costData.total_estimated)}</span>
        </div>

        {/* Adjustments */}
        {adjustments && (
          <div className="adjustments-section">
            <h4>Applied Adjustments</h4>
            <div className="adjustment-item">
              <span>City Tier</span>
              <span>Tier {adjustments.city_tier} (×{adjustments.city_tier_multiplier})</span>
            </div>
            <div className="adjustment-item">
              <span>Age Group</span>
              <span>{adjustments.age_bracket} (×{adjustments.age_multiplier})</span>
            </div>
            {adjustments.comorbidity_multiplier !== 1 && (
              <div className="adjustment-item">
                <span>Comorbidities</span>
                <span>×{adjustments.comorbidity_multiplier}</span>
              </div>
            )}
            {adjustments.comorbidity_notes?.map((note, i) => (
              <div key={i} className="adjustment-item" style={{ color: 'var(--warning)', fontSize: '0.75rem' }}>
                <span>⚠️ {note}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
