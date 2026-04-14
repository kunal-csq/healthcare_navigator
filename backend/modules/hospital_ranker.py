"""
Hospital Ranker Module
Ranks and recommends hospitals based on specialization match, rating, affordability, and distance.
"""
import json
import math
import random
from pathlib import Path


DATA_DIR = Path(__file__).parent.parent / "data"


def _load_hospitals():
    """Load hospital dataset from JSON."""
    with open(DATA_DIR / "hospitals.json", "r") as f:
        return json.load(f)


def _haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in km using Haversine formula."""
    R = 6371  # Earth's radius in km
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


# Approximate city center coordinates for distance estimation
CITY_COORDS = {
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Bangalore": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Kolkata": (22.5726, 88.3639),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Chandigarh": (30.7333, 76.7794),
    "Gurugram": (28.4595, 77.0266),
    "Nagpur": (21.1458, 79.0882),
    "Lucknow": (26.8467, 80.9462),
    "Kochi": (9.9312, 76.2673),
    "Vellore": (12.9165, 79.1325),
    "Ludhiana": (30.9010, 75.8573),
    "Coimbatore": (11.0168, 76.9558),
    "Indore": (22.7196, 75.8577),
    "Bhopal": (23.2599, 77.4126),
    "Visakhapatnam": (17.6868, 83.2185),
    "Patna": (25.6093, 85.1376),
    "Surat": (21.1702, 72.8311),
    "Ranchi": (23.3441, 85.3096),
    "Guwahati": (26.1445, 91.7362),
}


def rank_hospitals(clinical_result: dict, parsed_query: dict) -> list:
    """
    Rank hospitals based on weighted scoring algorithm.
    
    Scoring formula:
        score = 0.35 * specialization_match 
              + 0.25 * rating_score 
              + 0.25 * affordability_score 
              + 0.15 * distance_score
    
    Args:
        clinical_result: Output from clinical_mapper.map_symptoms_to_condition()
        parsed_query: Output from query_parser.parse_query()
        
    Returns:
        List of top hospitals with scores, sorted by final score descending.
    """
    hospitals = _load_hospitals()
    specialty_needed = clinical_result.get("specialty", "")
    procedure_needed = clinical_result.get("primary_procedure", "")
    location = parsed_query.get("location")
    budget = parsed_query.get("budget")
    
    scored_hospitals = []
    
    for hospital in hospitals:
        # Skip hospitals that don't offer the needed procedure
        if procedure_needed and procedure_needed not in hospital.get("procedure_costs", {}):
            continue
        
        # --- 1. Specialization Match (0-1) ---
        specialties = hospital.get("specialties", [])
        if specialty_needed in specialties:
            spec_score = 1.0
        elif any(s in specialties for s in clinical_result.get("procedures", [])):
            spec_score = 0.6
        else:
            spec_score = 0.2
        
        # --- 2. Rating Score (0-1) ---
        rating = hospital.get("rating", 3.0)
        rating_score = rating / 5.0
        
        # --- 3. Affordability Score (0-1) ---
        procedure_costs = hospital.get("procedure_costs", {}).get(procedure_needed, {})
        min_cost = procedure_costs.get("min", 100000)
        max_cost = procedure_costs.get("max", 500000)
        avg_cost = (min_cost + max_cost) / 2
        
        if budget:
            if avg_cost <= budget:
                # Within budget - higher score for being further under budget
                affordability_score = min(1.0, 0.5 + 0.5 * (budget - avg_cost) / budget)
            else:
                # Over budget - penalize proportionally
                over_ratio = (avg_cost - budget) / budget
                affordability_score = max(0.0, 0.5 - over_ratio)
        else:
            # No budget specified - score based on price category
            price_category = hospital.get("price_category", "mid")
            affordability_score = {"budget": 0.9, "mid": 0.6, "premium": 0.3}.get(price_category, 0.5)
        
        # --- 4. Distance Score (0-1) ---
        if location and location in CITY_COORDS:
            user_lat, user_lon = CITY_COORDS[location]
            hosp_lat = hospital.get("latitude", user_lat)
            hosp_lon = hospital.get("longitude", user_lon)
            distance_km = _haversine_distance(user_lat, user_lon, hosp_lat, hosp_lon)
        elif location:
            # Location specified but not in coords - give same-city bonus
            hospital_city = hospital.get("city", "")
            if location.lower() == hospital_city.lower():
                distance_km = random.uniform(5, 25)
            else:
                distance_km = random.uniform(200, 1500)
        else:
            # No location - use random mock distance
            distance_km = random.uniform(10, 500)
        
        # Convert distance to score (closer = higher score)
        if distance_km <= 10:
            distance_score = 1.0
        elif distance_km <= 50:
            distance_score = 0.8
        elif distance_km <= 200:
            distance_score = 0.5
        elif distance_km <= 500:
            distance_score = 0.3
        else:
            distance_score = 0.1
        
        # --- Calculate weighted final score ---
        final_score = (
            0.35 * spec_score
            + 0.25 * rating_score
            + 0.25 * affordability_score
            + 0.15 * distance_score
        )
        
        scored_hospitals.append({
            "id": hospital["id"],
            "name": hospital["name"],
            "city": hospital["city"],
            "state": hospital.get("state", ""),
            "rating": rating,
            "price_category": hospital["price_category"],
            "accreditation": hospital.get("accreditation", ""),
            "distance_km": round(distance_km, 1),
            "estimated_cost_range": f"₹{min_cost:,} - ₹{max_cost:,}",
            "cost_min": min_cost,
            "cost_max": max_cost,
            "strengths": hospital.get("strengths", ""),
            "specialties": specialties,
            "score": round(final_score, 3),
            "score_breakdown": {
                "specialization": round(spec_score, 2),
                "rating": round(rating_score, 2),
                "affordability": round(affordability_score, 2),
                "distance": round(distance_score, 2),
            },
        })
    
    # Sort by score descending
    scored_hospitals.sort(key=lambda x: x["score"], reverse=True)
    
    # Return top 5
    return scored_hospitals[:5]
