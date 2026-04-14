# 🏥 AI-Powered Healthcare Navigator & Cost Estimator for India

A decision-support system that converts natural language health queries into probable medical conditions, hospital recommendations, detailed cost estimations, and confidence scores.

## 🚀 Quick Start

### Prerequisites
- **Python 3.9+** with pip
- **Node.js 18+** with npm

### 1. Start the Backend (FastAPI)

```bash
# From project root
pip install fastapi uvicorn pydantic
cd healthcare_project
uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### 2. Start the Frontend (React)

```bash
# In a new terminal
cd healthcare_project/frontend
npm install
npm run dev
```

The UI will be available at `http://localhost:5173`

## 📋 Features

- **Natural Language Input** - Type symptoms like "chest pain while walking" or "knee replacement under 3 lakh in Nagpur"
- **Clinical Mapping** - Maps symptoms → ICD-10 conditions → procedures
- **Hospital Ranking** - Weighted scoring: specialization (35%), rating (25%), affordability (25%), distance (15%)
- **Cost Estimation** - Detailed breakdown adjusted for city tier, age, and comorbidities
- **Confidence Scoring** - Transparency on AI certainty
- **Responsible AI** - Prominent disclaimers on every result

## 🏗️ Architecture

```
healthcare_project/
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── data/
│   │   ├── hospitals.json      # 30 hospitals dataset
│   │   └── conditions.json     # ICD-10 mappings
│   └── modules/
│       ├── query_parser.py     # NLP query parsing
│       ├── clinical_mapper.py  # Symptom→condition mapping
│       ├── hospital_ranker.py  # Weighted hospital scoring
│       └── cost_estimator.py   # Cost breakdown engine
├── frontend/
│   └── src/
│       ├── App.jsx             # Main application
│       ├── api.js              # Backend API client
│       ├── index.css           # Design system
│       └── components/
│           ├── ChatInput.jsx
│           ├── ResultsDashboard.jsx
│           ├── HospitalCard.jsx
│           ├── CostBreakdown.jsx
│           ├── ConfidenceBadge.jsx
│           └── Disclaimer.jsx
├── app.py                      # Original Flask analytics
├── data.csv                    # Original hospital data
└── README.md
```

## 📊 Sample Queries

| Query | What it detects |
|-------|----------------|
| `chest pain while walking` | Cardiac condition, cardiology hospitals |
| `knee replacement under 3 lakh in Nagpur` | Procedure + budget + location |
| `cataract surgery for 70 year old with diabetes in Delhi` | Age + comorbidity adjustments |
| `kidney stone severe pain in Mumbai` | Condition + city filter |
| `appendix pain nausea vomiting` | Emergency symptoms |

## ⚠️ Disclaimer

This is a **prototype with mock data** for educational purposes only. It does NOT provide real medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional.
