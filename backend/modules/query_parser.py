"""
Query Parser Module
Extracts symptoms, location, budget, age, and comorbidities from natural language health queries.
"""
import re


# Indian city names for location detection
INDIAN_CITIES = [
    "delhi", "mumbai", "bangalore", "bengaluru", "chennai", "hyderabad",
    "kolkata", "pune", "ahmedabad", "jaipur", "chandigarh", "gurugram",
    "gurgaon", "nagpur", "lucknow", "kochi", "cochin", "vellore",
    "ludhiana", "coimbatore", "indore", "bhopal", "visakhapatnam",
    "vizag", "patna", "surat", "ranchi", "guwahati", "allahabad",
    "prayagraj", "varanasi", "agra", "mysore", "mysuru", "nashik",
    "aurangabad", "belgaum", "belagavi", "noida", "faridabad", "thane"
]

# City name normalization map
CITY_NORMALIZE = {
    "bengaluru": "Bangalore",
    "gurgaon": "Gurugram",
    "cochin": "Kochi",
    "vizag": "Visakhapatnam",
    "prayagraj": "Allahabad",
    "mysuru": "Mysore",
    "belagavi": "Belgaum",
}

# Comorbidity keywords
COMORBIDITY_KEYWORDS = {
    "diabetes": ["diabetes", "diabetic", "sugar", "blood sugar", "type 2", "type 1"],
    "hypertension": ["hypertension", "high bp", "high blood pressure", "bp problem"],
    "heart_disease": ["heart disease", "cardiac", "heart problem", "heart condition"],
    "obesity": ["obese", "obesity", "overweight", "heavy weight"],
    "asthma": ["asthma", "asthmatic", "breathing problem"],
    "kidney_disease": ["kidney disease", "renal", "kidney problem", "ckd"],
}

# Budget patterns
BUDGET_PATTERNS = [
    r'(?:under|below|less than|within|upto|up to|max|maximum)\s*(?:rs\.?|₹|inr)?\s*([\d,]+)\s*(?:lakh|lac|l)?',
    r'(?:rs\.?|₹|inr)\s*([\d,]+)\s*(?:lakh|lac|l)?',
    r'([\d,]+)\s*(?:lakh|lac|l)',
    r'budget\s*(?:of|is|:)?\s*(?:rs\.?|₹|inr)?\s*([\d,]+)\s*(?:lakh|lac|l)?',
]

# Age patterns
AGE_PATTERNS = [
    r'(?:age|aged|i am|i\'m|patient is)\s*(\d{1,3})',
    r'(\d{1,3})\s*(?:year|yr|y)(?:s)?\s*(?:old)?',
]


def parse_query(query: str) -> dict:
    """
    Parse a natural language health query and extract structured information.
    
    Args:
        query: Natural language health query string
        
    Returns:
        Dictionary with extracted fields:
        - raw_query: original query
        - symptoms: list of symptom keywords found
        - location: detected city name (title case) or None
        - budget: budget in rupees (int) or None
        - age: detected age (int) or None
        - comorbidities: list of detected comorbidities
    """
    query_lower = query.lower().strip()
    
    result = {
        "raw_query": query,
        "symptoms": [],
        "location": None,
        "budget": None,
        "age": None,
        "comorbidities": [],
    }
    
    # --- Extract Location ---
    for city in INDIAN_CITIES:
        # Use word boundary matching for cities
        pattern = r'\b' + re.escape(city) + r'\b'
        if re.search(pattern, query_lower):
            normalized = CITY_NORMALIZE.get(city, city.title())
            result["location"] = normalized
            break
    
    # --- Extract Budget ---
    for pattern in BUDGET_PATTERNS:
        match = re.search(pattern, query_lower)
        if match:
            amount_str = match.group(1).replace(",", "")
            amount = int(amount_str)
            # Check if "lakh" was in the matched text
            full_match = match.group(0).lower()
            if any(x in full_match for x in ["lakh", "lac", " l"]):
                amount = amount * 100000
            elif amount < 100:
                # Likely in lakhs if small number with "lakh" context
                amount = amount * 100000
            result["budget"] = amount
            break
    
    # --- Extract Age ---
    for pattern in AGE_PATTERNS:
        match = re.search(pattern, query_lower)
        if match:
            age = int(match.group(1))
            if 0 < age < 120:
                result["age"] = age
                break
    
    # --- Extract Comorbidities ---
    for condition, keywords in COMORBIDITY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in query_lower:
                result["comorbidities"].append(condition)
                break
    
    # --- Extract Symptoms (cleaned query minus location/budget/age info) ---
    # Remove location, budget, age references to get clean symptom text
    symptom_text = query_lower
    
    # Remove city names
    for city in INDIAN_CITIES:
        symptom_text = re.sub(r'\b' + re.escape(city) + r'\b', '', symptom_text)
    
    # Remove budget references
    for pattern in BUDGET_PATTERNS:
        symptom_text = re.sub(pattern, '', symptom_text)
    
    # Remove age references
    for pattern in AGE_PATTERNS:
        symptom_text = re.sub(pattern, '', symptom_text)
    
    # Remove common filler words
    filler_words = [
        'in', 'at', 'near', 'around', 'for', 'with', 'the', 'a', 'an',
        'i have', 'i am having', 'suffering from', 'diagnosed with',
        'need', 'want', 'looking for', 'find', 'hospital', 'treatment',
        'doctor', 'please', 'help', 'me', 'my', 'best', 'good',
        'under', 'below', 'less than', 'within', 'cost', 'price',
        'cheap', 'affordable', 'budget', 'premium',
    ]
    
    for filler in sorted(filler_words, key=len, reverse=True):
        symptom_text = re.sub(r'\b' + re.escape(filler) + r'\b', ' ', symptom_text)
    
    # Clean up and extract remaining meaningful words/phrases
    symptom_text = re.sub(r'\s+', ' ', symptom_text).strip()
    
    # The cleaned text IS the symptom description
    if symptom_text:
        result["symptoms"] = [s.strip() for s in symptom_text.split() if len(s.strip()) > 2]
    
    # Also keep the raw symptom text for fuzzy matching
    result["symptom_text"] = symptom_text
    
    return result
