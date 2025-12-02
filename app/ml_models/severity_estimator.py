import re

def estimate_text_severity(text: str, disaster_type: str):
    """
    Estimate severity of disaster from text description
    Returns: severity_score (0-100)
    """
    severity_score = 50.0  # Base score
    
    text_lower = text.lower()
    
    # High severity keywords
    high_severity_keywords = [
        'massive', 'catastrophic', 'devastating', 'severe', 'major',
        'complete destruction', 'total collapse', 'widespread',
        'many casualties', 'hundreds', 'thousands', 'death toll'
    ]
    
    # Medium severity keywords
    medium_severity_keywords = [
        'significant', 'substantial', 'considerable', 'serious',
        'multiple', 'several', 'damaged', 'affected'
    ]
    
    # Low severity keywords
    low_severity_keywords = [
        'minor', 'small', 'limited', 'isolated', 'few', 'slight'
    ]
    
    # Check for high severity
    high_matches = sum(1 for keyword in high_severity_keywords if keyword in text_lower)
    if high_matches >= 2:
        severity_score = 90.0
    elif high_matches == 1:
        severity_score = 75.0
    
    # Check for medium severity
    medium_matches = sum(1 for keyword in medium_severity_keywords if keyword in text_lower)
    if medium_matches >= 2 and severity_score < 75:
        severity_score = 65.0
    elif medium_matches == 1 and severity_score < 75:
        severity_score = 55.0
    
    # Check for low severity
    low_matches = sum(1 for keyword in low_severity_keywords if keyword in text_lower)
    if low_matches >= 1:
        severity_score = min(severity_score, 40.0)
    
    # Look for numerical indicators
    # Deaths mentioned
    death_patterns = [
        r'(\d+)\s*(?:people\s*)?(?:killed|died|deaths?)',
        r'death\s*toll\s*(?:of\s*)?(\d+)',
        r'(\d+)\s*casualties'
    ]
    
    for pattern in death_patterns:
        match = re.search(pattern, text_lower)
        if match:
            deaths = int(match.group(1))
            if deaths > 100:
                severity_score = max(severity_score, 95.0)
            elif deaths > 50:
                severity_score = max(severity_score, 85.0)
            elif deaths > 10:
                severity_score = max(severity_score, 75.0)
            elif deaths > 0:
                severity_score = max(severity_score, 65.0)
            break
    
    # Injuries mentioned
    injury_patterns = [
        r'(\d+)\s*(?:people\s*)?injured',
        r'(\d+)\s*wounded'
    ]
    
    for pattern in injury_patterns:
        match = re.search(pattern, text_lower)
        if match:
            injuries = int(match.group(1))
            if injuries > 500:
                severity_score = max(severity_score, 85.0)
            elif injuries > 100:
                severity_score = max(severity_score, 75.0)
            elif injuries > 50:
                severity_score = max(severity_score, 65.0)
            break
    
    # Buildings collapsed
    building_patterns = [
        r'(\d+)\s*buildings?\s*collapsed',
        r'(\d+)\s*buildings?\s*destroyed'
    ]
    
    for pattern in building_patterns:
        match = re.search(pattern, text_lower)
        if match:
            buildings = int(match.group(1))
            if buildings > 100:
                severity_score = max(severity_score, 90.0)
            elif buildings > 50:
                severity_score = max(severity_score, 80.0)
            elif buildings > 10:
                severity_score = max(severity_score, 70.0)
            break
    
    # Disaster-specific adjustments
    if disaster_type == "Earthquake":
        if "magnitude" in text_lower:
            magnitude_match = re.search(r'magnitude\s*(\d+\.?\d*)', text_lower)
            if magnitude_match:
                magnitude = float(magnitude_match.group(1))
                if magnitude >= 7.0:
                    severity_score = max(severity_score, 90.0)
                elif magnitude >= 6.0:
                    severity_score = max(severity_score, 75.0)
                elif magnitude >= 5.0:
                    severity_score = max(severity_score, 60.0)
    
    # Cap severity between 0 and 100
    severity_score = max(0.0, min(100.0, severity_score))
    
    return round(severity_score, 2)