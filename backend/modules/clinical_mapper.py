"""
Clinical Mapper Module
Maps symptoms to medical conditions using ICD-10 mock mapping with fuzzy keyword matching.
"""
import json
import os
from pathlib import Path


# Load conditions data
DATA_DIR = Path(__file__).parent.parent / "data"


def _load_conditions():
    """Load conditions dataset from JSON."""
    with open(DATA_DIR / "conditions.json", "r") as f:
        return json.load(f)


def map_symptoms_to_condition(parsed_query: dict) -> dict:
    """
    Map extracted symptoms to a probable medical condition.
    
    Uses fuzzy keyword matching against the symptom-condition database.
    Returns the best matching condition with confidence score.
    
    Args:
        parsed_query: Output from query_parser.parse_query()
        
    Returns:
        Dictionary with:
        - condition: Condition name
        - icd_code: ICD-10 code
        - severity: low/medium/high/critical
        - specialty: Medical specialty
        - procedures: List of relevant procedures
        - primary_procedure: Main recommended procedure
        - confidence: 0-1 confidence score
        - description: Condition description
        - match_details: How the match was determined
    """
    conditions_data = _load_conditions()
    symptom_map = conditions_data["symptom_condition_map"]
    
    symptom_text = parsed_query.get("symptom_text", "").lower()
    symptom_words = parsed_query.get("symptoms", [])
    raw_query = parsed_query.get("raw_query", "").lower()
    
    best_match = None
    best_score = 0
    match_details = []
    
    for entry in symptom_map:
        score = 0
        matched_symptoms = []
        
        for symptom_keyword in entry["symptoms"]:
            keyword_lower = symptom_keyword.lower()
            
            # Exact phrase match in raw query (highest weight)
            if keyword_lower in raw_query:
                score += 3
                matched_symptoms.append(symptom_keyword)
                continue
            
            # Exact phrase match in cleaned symptom text
            if keyword_lower in symptom_text:
                score += 2.5
                matched_symptoms.append(symptom_keyword)
                continue
            
            # Individual word matching
            keyword_words = keyword_lower.split()
            word_matches = sum(1 for w in keyword_words if w in symptom_words or w in symptom_text)
            if word_matches > 0:
                score += (word_matches / len(keyword_words)) * 2
                matched_symptoms.append(symptom_keyword)
        
        if score > best_score:
            best_score = score
            best_match = entry
            match_details = matched_symptoms
    
    if best_match is None or best_score < 1:
        return {
            "condition": "General Medical Consultation Required",
            "icd_code": "Z71.1",
            "severity": "low",
            "specialty": "general_surgery",
            "procedures": ["ct_scan"],
            "primary_procedure": "ct_scan",
            "confidence": 0.25,
            "description": "Symptoms could not be mapped to a specific condition. Please consult a general physician for proper diagnosis.",
            "match_details": [],
        }
    
    # Calculate confidence based on match quality
    max_possible_score = len(best_match["symptoms"]) * 3
    match_ratio = min(best_score / max(max_possible_score, 1), 1.0)
    confidence = best_match["confidence_base"] * (0.5 + 0.5 * match_ratio)
    
    # Boost confidence if multiple symptoms matched
    if len(match_details) > 1:
        confidence = min(confidence * 1.1, 0.95)
    
    # Reduce confidence if query is very short/vague
    if len(symptom_words) <= 1:
        confidence *= 0.85
    
    return {
        "condition": best_match["condition"],
        "icd_code": best_match["icd_code"],
        "severity": best_match["severity"],
        "specialty": best_match["specialty"],
        "procedures": best_match["procedures"],
        "primary_procedure": best_match["primary_procedure"],
        "confidence": round(min(confidence, 0.95), 2),
        "description": best_match["description"],
        "match_details": match_details,
    }
