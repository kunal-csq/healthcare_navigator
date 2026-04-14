"""
Cost Estimator Module
Generates detailed cost breakdowns adjusted for city tier, age, and comorbidities.
"""
import json
from pathlib import Path


DATA_DIR = Path(__file__).parent.parent / "data"


def _load_conditions():
    """Load conditions dataset for modifiers."""
    with open(DATA_DIR / "conditions.json", "r") as f:
        return json.load(f)


def _get_age_bracket(age: int) -> str:
    """Determine age bracket from age."""
    if age is None:
        return "19-40"
    if age <= 18:
        return "0-18"
    elif age <= 40:
        return "19-40"
    elif age <= 60:
        return "41-60"
    elif age <= 75:
        return "61-75"
    else:
        return "76+"


def _get_city_tier(city: str) -> int:
    """Get the city tier (1, 2, or 3)."""
    conditions = _load_conditions()
    city_tiers = conditions.get("city_tiers", {})
    
    if city:
        city_title = city.title()
        if city_title in city_tiers.get("tier_1", []):
            return 1
        elif city_title in city_tiers.get("tier_2", []):
            return 2
        elif city_title in city_tiers.get("tier_3", []):
            return 3
    return 1  # Default to tier 1


# City tier cost multipliers
CITY_TIER_MULTIPLIERS = {
    1: 1.0,   # Metro cities - base pricing
    2: 0.80,  # Tier 2 - 20% cheaper
    3: 0.65,  # Tier 3 - 35% cheaper
}


def estimate_costs(
    clinical_result: dict,
    parsed_query: dict,
    hospital: dict = None,
) -> dict:
    """
    Generate a detailed cost breakdown for the recommended procedure.
    
    Cost components:
    - Procedure cost (base)
    - Doctor/surgeon fees
    - Hospital stay (per day × estimated days)
    - Diagnostics (pre-op tests)
    - Medicines (post-op)
    - Contingency buffer (10%)
    
    Adjustments applied for:
    - City tier (Tier 1/2/3 multiplier)
    - Patient age (pediatric/elderly premium)
    - Comorbidities (additional risk costs)
    
    Args:
        clinical_result: Output from clinical_mapper
        parsed_query: Output from query_parser
        hospital: Optional specific hospital data for cost reference
        
    Returns:
        Detailed cost breakdown dictionary
    """
    conditions_data = _load_conditions()
    procedure = clinical_result.get("primary_procedure", "ct_scan")
    location = parsed_query.get("location")
    age = parsed_query.get("age")
    comorbidities = parsed_query.get("comorbidities", [])
    severity = clinical_result.get("severity", "medium")
    
    # --- Base procedure cost ---
    if hospital:
        proc_costs = hospital.get("procedure_costs", {}).get(procedure, {})
        base_min = proc_costs.get("min", proc_costs.get("cost_min", 50000))
        base_max = proc_costs.get("max", proc_costs.get("cost_max", 200000))
    else:
        # Default base costs by procedure
        default_costs = {
            "angioplasty": (150000, 350000),
            "bypass_surgery": (200000, 500000),
            "knee_replacement": (180000, 400000),
            "hip_replacement": (200000, 450000),
            "appendectomy": (40000, 90000),
            "hernia_repair": (50000, 110000),
            "cataract_surgery": (25000, 60000),
            "spinal_fusion": (300000, 650000),
            "kidney_stone_removal": (50000, 130000),
            "gallbladder_removal": (50000, 120000),
            "chemotherapy_cycle": (20000, 60000),
            "dialysis_session": (1000, 3000),
            "echocardiography": (2000, 5000),
            "mri_scan": (3000, 8000),
            "ct_scan": (2000, 5000),
        }
        base_min, base_max = default_costs.get(procedure, (50000, 200000))
    
    # Use midpoint as base
    base_procedure_cost = (base_min + base_max) / 2
    
    # --- City tier adjustment ---
    city_tier = _get_city_tier(location)
    tier_multiplier = CITY_TIER_MULTIPLIERS.get(city_tier, 1.0)
    
    # --- Age adjustment ---
    age_bracket = _get_age_bracket(age)
    age_modifiers = conditions_data.get("age_modifiers", {})
    age_data = age_modifiers.get(age_bracket, {"cost_multiplier": 1.0, "label": "Adult"})
    age_multiplier = age_data["cost_multiplier"]
    
    # --- Comorbidity adjustment ---
    comorbidity_modifiers = conditions_data.get("comorbidity_modifiers", {})
    comorbidity_multiplier = 1.0
    comorbidity_notes = []
    for comorb in comorbidities:
        if comorb in comorbidity_modifiers:
            modifier = comorbidity_modifiers[comorb]
            comorbidity_multiplier *= modifier["cost_multiplier"]
            comorbidity_notes.append(modifier["risk_text"])
    
    # --- Combined multiplier ---
    total_multiplier = tier_multiplier * age_multiplier * comorbidity_multiplier
    
    # --- Calculate cost components ---
    procedure_cost = int(base_procedure_cost * total_multiplier)
    
    # Doctor/Surgeon fees (typically 15-25% of procedure cost)
    doctor_fees = int(procedure_cost * 0.20)
    
    # Hospital stay estimation based on severity
    stay_days = {"low": 1, "medium": 3, "high": 5, "critical": 7}.get(severity, 3)
    if age and age > 65:
        stay_days += 2  # Elderly need longer stays
    
    daily_room_cost = int(3000 * tier_multiplier)
    if hospital:
        price_cat = hospital.get("price_category", "mid")
        daily_room_cost = {"budget": 1500, "mid": 3000, "premium": 6000}.get(price_cat, 3000)
        daily_room_cost = int(daily_room_cost * tier_multiplier)
    
    hospital_stay_cost = daily_room_cost * stay_days
    
    # Diagnostics (pre-op tests, imaging)
    diagnostics_cost = int(procedure_cost * 0.08)
    
    # Medicines (post-op medicines, consumables)
    medicines_cost = int(procedure_cost * 0.06)
    
    # Subtotal
    subtotal = procedure_cost + doctor_fees + hospital_stay_cost + diagnostics_cost + medicines_cost
    
    # Contingency buffer (10%)
    contingency = int(subtotal * 0.10)
    
    # Total
    total = subtotal + contingency
    
    # Cost range (±15%)
    cost_range_min = int(total * 0.85)
    cost_range_max = int(total * 1.15)
    
    return {
        "procedure_cost": procedure_cost,
        "doctor_fees": doctor_fees,
        "hospital_stay": hospital_stay_cost,
        "hospital_stay_days": stay_days,
        "daily_room_cost": daily_room_cost,
        "diagnostics": diagnostics_cost,
        "medicines": medicines_cost,
        "contingency": contingency,
        "total_estimated": total,
        "cost_range": f"₹{cost_range_min:,} - ₹{cost_range_max:,}",
        "cost_range_min": cost_range_min,
        "cost_range_max": cost_range_max,
        "adjustments": {
            "city_tier": city_tier,
            "city_tier_multiplier": tier_multiplier,
            "age_bracket": age_data["label"],
            "age_multiplier": age_multiplier,
            "comorbidity_multiplier": round(comorbidity_multiplier, 2),
            "comorbidity_notes": comorbidity_notes,
        },
        "currency": "INR",
    }
