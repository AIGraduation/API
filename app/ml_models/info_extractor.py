import re

def extract_damage_info(text: str):
    """
    Extract detailed damage information from text
    Returns: dictionary with extracted information
    """
    text_lower = text.lower()
    
    extracted = {
        "deaths": None,
        "injuries": None,
        "missing_persons": None,
        "buildings_collapsed": None,
        "roads_damaged": None,
        "financial_loss": None,
        "other_damages": None
    }
    
    # Extract deaths
    death_patterns = [
        r'(\d+)\s*(?:people\s*)?(?:killed|died|deaths?|dead)',
        r'death\s*toll\s*(?:of\s*)?(\d+)',
        r'(\d+)\s*(?:fatalities|casualties)',
        r'killing\s*(\d+)',
        r'(\d+)\s*lives?\s*lost'
    ]
    
    for pattern in death_patterns:
        match = re.search(pattern, text_lower)
        if match:
            extracted["deaths"] = f"{match.group(1)} people"
            break
    
    # If no number found but deaths mentioned
    if not extracted["deaths"]:
        if any(word in text_lower for word in ['killed', 'died', 'deaths', 'fatalities']):
            if 'multiple' in text_lower or 'several' in text_lower:
                extracted["deaths"] = "Multiple people"
            elif 'many' in text_lower:
                extracted["deaths"] = "Many people"
    
    # Extract injuries
    injury_patterns = [
        r'(\d+)\s*(?:people\s*)?injured',
        r'(\d+)\s*wounded',
        r'injuring\s*(\d+)',
        r'(\d+)\s*hurt'
    ]
    
    for pattern in injury_patterns:
        match = re.search(pattern, text_lower)
        if match:
            extracted["injuries"] = f"{match.group(1)} people"
            break
    
    # If no number found but injuries mentioned
    if not extracted["injuries"]:
        if any(word in text_lower for word in ['injured', 'wounded', 'hurt']):
            if 'multiple' in text_lower or 'several' in text_lower:
                extracted["injuries"] = "Multiple people"
            elif 'many' in text_lower:
                extracted["injuries"] = "Many people"
    
    # Extract missing persons
    missing_patterns = [
        r'(\d+)\s*(?:people\s*)?missing',
        r'(\d+)\s*(?:people\s*)?unaccounted',
        r'missing\s*(?:persons?)?\s*(?::\s*)?(\d+)'
    ]
    
    for pattern in missing_patterns:
        match = re.search(pattern, text_lower)
        if match:
            extracted["missing_persons"] = f"{match.group(1)} people"
            break
    
    # Extract buildings collapsed
    building_patterns = [
        r'(\d+)\s*buildings?\s*collapsed',
        r'(\d+)\s*buildings?\s*destroyed',
        r'(\d+)\s*structures?\s*collapsed',
        r'(\d+)\s*homes?\s*destroyed',
        r'collapse\s*of\s*(\d+)\s*buildings?'
    ]
    
    for pattern in building_patterns:
        match = re.search(pattern, text_lower)
        if match:
            extracted["buildings_collapsed"] = f"{match.group(1)} buildings"
            break
    
    # If no number found but collapse mentioned
    if not extracted["buildings_collapsed"]:
        if any(word in text_lower for word in ['collapsed', 'collapse', 'destroyed buildings']):
            if 'several' in text_lower or 'multiple' in text_lower:
                extracted["buildings_collapsed"] = "Several buildings"
            elif 'many' in text_lower:
                extracted["buildings_collapsed"] = "Many buildings"
    
    # Extract roads damaged
    road_patterns = [
        r'(\d+)\s*roads?\s*damaged',
        r'(\d+)\s*roads?\s*destroyed',
        r'(\d+)\s*roads?\s*blocked',
        r'(\d+)\s*highways?\s*damaged'
    ]
    
    for pattern in road_patterns:
        match = re.search(pattern, text_lower)
        if match:
            extracted["roads_damaged"] = f"{match.group(1)} roads"
            break
    
    # If no number found but roads mentioned
    if not extracted["roads_damaged"]:
        if any(word in text_lower for word in ['roads damaged', 'highways damaged', 'roads blocked']):
            extracted["roads_damaged"] = "Multiple roads"
    
    # Extract financial loss
    financial_patterns = [
        r'\$(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:million|billion|m|b)',
        r'(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:million|billion)\s*dollars?',
        r'loss(?:es)?\s*(?:of\s*)?\$(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:million|billion)?',
        r'damage(?:s)?\s*(?:of\s*)?\$(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:million|billion)?'
    ]
    
    for pattern in financial_patterns:
        match = re.search(pattern, text_lower)
        if match:
            amount = match.group(1)
            if 'billion' in text_lower or ' b' in text_lower:
                extracted["financial_loss"] = f"${amount} billion"
            elif 'million' in text_lower or ' m' in text_lower:
                extracted["financial_loss"] = f"${amount} million"
            else:
                extracted["financial_loss"] = f"${amount}"
            break
    
    # Extract other damages (vehicles, infrastructure, etc.)
    other_damages = []
    
    if 'vehicle' in text_lower or 'car' in text_lower:
        vehicle_match = re.search(r'(\d+)\s*(?:vehicles?|cars?)', text_lower)
        if vehicle_match:
            other_damages.append(f"{vehicle_match.group(1)} vehicles damaged")
        else:
            other_damages.append("Vehicles damaged")
    
    if 'bridge' in text_lower:
        bridge_match = re.search(r'(\d+)\s*bridges?', text_lower)
        if bridge_match:
            other_damages.append(f"{bridge_match.group(1)} bridges affected")
        else:
            other_damages.append("Bridge damage reported")
    
    if 'power' in text_lower or 'electricity' in text_lower:
        other_damages.append("Power outages")
    
    if 'water supply' in text_lower or 'water system' in text_lower:
        other_damages.append("Water supply disrupted")
    
    if other_damages:
        extracted["other_damages"] = "; ".join(other_damages)
    
    return extracted