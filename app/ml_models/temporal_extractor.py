import re
from datetime import datetime

def extract_temporal_info(text: str):
    """
    Extract temporal information (date, time) from text
    Returns: dictionary with temporal information
    """
    text_lower = text.lower()
    
    temporal_info = {
        "day": "Unknown",
        "date": None,
        "month": "Unknown",
        "year": None,
        "hour": None,
        "am_pm": "Unknown",
        "raw_text": None
    }
    
    # Days of the week
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    for day in days:
        if day in text_lower:
            temporal_info["day"] = day.capitalize()
            break
    
    # Months
    months = [
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december'
    ]
    for i, month in enumerate(months):
        if month in text_lower:
            temporal_info["month"] = month.capitalize()
            break
    
    # Year (4 digits)
    year_match = re.search(r'\b(19\d{2}|20\d{2})\b', text)
    if year_match:
        temporal_info["year"] = int(year_match.group(1))
    
    # Date patterns (various formats)
    date_patterns = [
        r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(' + '|'.join(months) + r')',
        r'(' + '|'.join(months) + r')\s+(\d{1,2})(?:st|nd|rd|th)?',
        r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, text_lower)
        if match:
            if pattern == date_patterns[0]:  # "12th of March" format
                temporal_info["date"] = int(match.group(1))
                temporal_info["month"] = match.group(2).capitalize()
            elif pattern == date_patterns[1]:  # "March 12th" format
                temporal_info["month"] = match.group(1).capitalize()
                temporal_info["date"] = int(match.group(2))
            elif pattern == date_patterns[2]:  # "12/03/2024" format
                temporal_info["date"] = int(match.group(1))
                temporal_info["month"] = int(match.group(2))
                year = match.group(3)
                if len(year) == 2:
                    year = "20" + year
                temporal_info["year"] = int(year)
            break
    
    # Time patterns
    time_patterns = [
        r'\b(\d{1,2}):(\d{2})\s*(am|pm)',
        r'\b(\d{1,2})\s*(am|pm)',
        r'\b(\d{1,2})\s*o\'?clock',
        r'quarter\s*to\s*(\d{1,2})',
        r'half\s*past\s*(\d{1,2})',
    ]
    
    for pattern in time_patterns:
        match = re.search(pattern, text_lower)
        if match:
            if 'quarter to' in pattern:
                temporal_info["hour"] = int(match.group(1))
                temporal_info["raw_text"] = f"Quarter to {match.group(1)}"
            elif 'half past' in pattern:
                temporal_info["hour"] = int(match.group(1))
                temporal_info["raw_text"] = f"Half past {match.group(1)}"
            else:
                temporal_info["hour"] = int(match.group(1))
                if len(match.groups()) >= 3 and match.group(3):
                    temporal_info["am_pm"] = match.group(3).upper()
                elif len(match.groups()) >= 2 and match.group(2):
                    temporal_info["am_pm"] = match.group(2).upper()
            break
    
    # Special time references
    if 'morning' in text_lower:
        temporal_info["am_pm"] = "AM"
        if not temporal_info["hour"]:
            temporal_info["raw_text"] = "Morning"
    elif 'afternoon' in text_lower:
        temporal_info["am_pm"] = "PM"
        if not temporal_info["hour"]:
            temporal_info["raw_text"] = "Afternoon"
    elif 'evening' in text_lower or 'night' in text_lower:
        temporal_info["am_pm"] = "PM"
        if not temporal_info["hour"]:
            temporal_info["raw_text"] = "Evening/Night"
    elif 'midnight' in text_lower:
        temporal_info["hour"] = 12
        temporal_info["am_pm"] = "AM"
        temporal_info["raw_text"] = "Midnight"
    elif 'noon' in text_lower:
        temporal_info["hour"] = 12
        temporal_info["am_pm"] = "PM"
        temporal_info["raw_text"] = "Noon"
    
    # Contextual phrases like "night of November 12"
    night_pattern = r'night\s*of\s*(' + '|'.join(months) + r')\s*(\d{1,2})'
    night_match = re.search(night_pattern, text_lower)
    if night_match:
        temporal_info["month"] = night_match.group(1).capitalize()
        temporal_info["date"] = int(night_match.group(2))
        temporal_info["am_pm"] = "PM"
        temporal_info["raw_text"] = f"Night of {night_match.group(1).capitalize()} {night_match.group(2)}"
    
    # Relative time (yesterday, today, last week, etc.)
    if 'yesterday' in text_lower:
        temporal_info["raw_text"] = "Yesterday"
    elif 'today' in text_lower:
        temporal_info["raw_text"] = "Today"
    elif 'last week' in text_lower:
        temporal_info["raw_text"] = "Last week"
    elif 'last month' in text_lower:
        temporal_info["raw_text"] = "Last month"
    
    return temporal_info