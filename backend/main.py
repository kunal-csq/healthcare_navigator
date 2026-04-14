"""
AI-Powered Healthcare Navigator & Cost Estimator for India
FastAPI Backend Application

Endpoints:
- POST /api/navigate - Main navigation endpoint (accepts health query)
- GET  /api/health   - Health check
- GET  /api/hospitals - List all hospitals
- GET  /api/sample-queries - Get example queries
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json
import os
from pathlib import Path

# Support both local (from project root) and deployed (from backend/) imports
try:
    from backend.modules.query_parser import parse_query
    from backend.modules.clinical_mapper import map_symptoms_to_condition
    from backend.modules.hospital_ranker import rank_hospitals
    from backend.modules.cost_estimator import estimate_costs
except ImportError:
    from modules.query_parser import parse_query
    from modules.clinical_mapper import map_symptoms_to_condition
    from modules.hospital_ranker import rank_hospitals
    from modules.cost_estimator import estimate_costs

app = FastAPI(
    title="Healthcare Navigator API",
    description="AI-Powered Healthcare Navigator & Cost Estimator for India",
    version="1.0.0",
)

# CORS - allow localhost dev + any Netlify domain
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
]

# Add Netlify URL from environment variable if set
NETLIFY_URL = os.environ.get("NETLIFY_URL", "")
if NETLIFY_URL:
    ALLOWED_ORIGINS.append(NETLIFY_URL)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for demo; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent / "data"

DISCLAIMER = (
    "⚕️ DISCLAIMER: This is an AI-generated estimate for informational and educational purposes only. "
    "This is NOT medical advice. The cost estimates are approximate and based on mock data. "
    "Actual costs may vary significantly. Please consult a qualified healthcare professional "
    "for proper diagnosis and treatment planning. In case of emergency, call 108 (National Ambulance) "
    "or visit your nearest hospital immediately."
)


class NavigateRequest(BaseModel):
    query: str
    location: Optional[str] = None
    budget: Optional[int] = None
    age: Optional[int] = None


class NavigateResponse(BaseModel):
    condition: str
    icd_code: str
    severity: str
    recommended_procedure: str
    procedure_description: str
    hospitals: list
    cost_breakdown: dict
    confidence_score: float
    disclaimer: str
    parsed_input: dict


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "Healthcare Navigator API"}


@app.post("/api/navigate")
def navigate(request: NavigateRequest):
    """
    Main navigation endpoint.
    Accepts a natural language health query and returns:
    - Probable condition mapping
    - Hospital recommendations
    - Cost estimation
    - Confidence score
    """
    if not request.query or len(request.query.strip()) < 3:
        raise HTTPException(status_code=400, detail="Query must be at least 3 characters.")
    
    # Step 1: Parse the query
    parsed = parse_query(request.query)
    
    # Override with explicit parameters if provided
    if request.location:
        parsed["location"] = request.location
    if request.budget:
        parsed["budget"] = request.budget
    if request.age:
        parsed["age"] = request.age
    
    # Step 2: Map symptoms to condition
    clinical_result = map_symptoms_to_condition(parsed)
    
    # Step 3: Rank hospitals
    hospital_recommendations = rank_hospitals(clinical_result, parsed)
    
    # Step 4: Estimate costs (using top hospital as reference if available)
    top_hospital = None
    if hospital_recommendations:
        # Load full hospital data for cost reference
        with open(DATA_DIR / "hospitals.json", "r") as f:
            all_hospitals = json.load(f)
        for h in all_hospitals:
            if h["id"] == hospital_recommendations[0]["id"]:
                top_hospital = h
                break
    
    cost_breakdown = estimate_costs(clinical_result, parsed, top_hospital)
    
    # Step 5: Build response
    response = {
        "condition": clinical_result["condition"],
        "icd_code": clinical_result["icd_code"],
        "severity": clinical_result["severity"],
        "recommended_procedure": clinical_result["primary_procedure"].replace("_", " ").title(),
        "procedure_description": clinical_result["description"],
        "hospitals": hospital_recommendations,
        "cost_breakdown": cost_breakdown,
        "confidence_score": clinical_result["confidence"],
        "disclaimer": DISCLAIMER,
        "parsed_input": {
            "detected_symptoms": parsed.get("symptom_text", ""),
            "detected_location": parsed.get("location"),
            "detected_budget": parsed.get("budget"),
            "detected_age": parsed.get("age"),
            "detected_comorbidities": parsed.get("comorbidities", []),
            "matched_keywords": clinical_result.get("match_details", []),
        },
    }
    
    return response


@app.get("/api/hospitals")
def list_hospitals():
    """Return all hospitals in the dataset."""
    with open(DATA_DIR / "hospitals.json", "r") as f:
        hospitals = json.load(f)
    return {
        "count": len(hospitals),
        "hospitals": [
            {
                "id": h["id"],
                "name": h["name"],
                "city": h["city"],
                "rating": h["rating"],
                "price_category": h["price_category"],
                "specialties": h["specialties"],
                "accreditation": h.get("accreditation", ""),
            }
            for h in hospitals
        ],
    }


@app.get("/api/sample-queries")
def sample_queries():
    """Return example queries users can try."""
    return {
        "queries": [
            {
                "text": "chest pain while walking",
                "description": "Symptom-based cardiac query",
            },
            {
                "text": "knee replacement under 3 lakh in Nagpur",
                "description": "Procedure + budget + location query",
            },
            {
                "text": "kidney stone severe pain in Mumbai",
                "description": "Condition + location query",
            },
            {
                "text": "cataract surgery for 70 year old with diabetes in Delhi",
                "description": "Full query with age + comorbidity",
            },
            {
                "text": "back pain and sciatica in Bangalore",
                "description": "Multiple symptoms + location",
            },
            {
                "text": "appendix pain nausea vomiting",
                "description": "Emergency symptom query",
            },
            {
                "text": "heart attack treatment in Hyderabad budget 5 lakh",
                "description": "Critical condition + budget query",
            },
            {
                "text": "hernia repair affordable hospital in Pune",
                "description": "Procedure + affordability query",
            },
        ]
    }
