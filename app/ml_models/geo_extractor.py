import re
import spacy

# Load spaCy model for Named Entity Recognition
# We'll use this for extracting location names
try:
    nlp = spacy.load("en_core_web_sm")
except:
    # Model will be downloaded during setup
    nlp = None

# Known coordinates for major disaster-prone cities (sample database)
KNOWN_LOCATIONS = {
    # Syria
    "hama": {"country": "Syria", "region": "Hama Governorate", "lat": 35.1333, "lon": 36.7500},
    "aleppo": {"country": "Syria", "region": "Aleppo Governorate", "lat": 36.2021, "lon": 37.1343},
    "damascus": {"country": "Syria", "region": "Damascus Governorate", "lat": 33.5138, "lon": 36.2765},
    
    # Turkey
    "istanbul": {"country": "Turkey", "region": "Istanbul Province", "lat": 41.0082, "lon": 28.9784},
    "ankara": {"country": "Turkey", "region": "Ankara Province", "lat": 39.9334, "lon": 32.8597},
    
    # USA
    "los angeles": {"country": "USA", "region": "California", "lat": 34.0522, "lon": -118.2437},
    "san francisco": {"country": "USA", "region": "California", "lat": 37.7749, "lon": -122.4194},
    "new york": {"country": "USA", "region": "New York", "lat": 40.7128, "lon": -74.0060},
    "miami": {"country": "USA", "region": "Florida", "lat": 25.7617, "lon": -80.1918},
    
    # Japan
    "tokyo": {"country": "Japan", "region": "Kanto", "lat": 35.6762, "lon": 139.6503},
    "osaka": {"country": "Japan", "region": "Kansai", "lat": 34.6937, "lon": 135.5023},
    
    # Philippines
    "manila": {"country": "Philippines", "region": "Metro Manila", "lat": 14.5995, "lon": 120.9842},
    
    # Indonesia
    "jakarta": {"country": "Indonesia", "region": "Java", "lat": -6.2088, "lon": 106.8456},
    
    # India
    "mumbai": {"country": "India", "region": "Maharashtra", "lat": 19.0760, "lon": 72.8777},
    "delhi": {"country": "India", "region": "Delhi", "lat": 28.7041, "lon": 77.1025},
    
    # Mexico
    "mexico city": {"country": "Mexico", "region": "Federal District", "lat": 19.4326, "lon": -99.1332},
    
    # Pakistan
    "karachi": {"country": "Pakistan", "region": "Sindh", "lat": 24.8607, "lon": 67.0011},
    
    # Bangladesh
    "dhaka": {"country": "Bangladesh", "region": "Dhaka Division", "lat": 23.8103, "lon": 90.4125},
}

def extract_geographic_info(text: str):
    """
    Extract geographic information (cities, regions, countries, coordinates) from text
    Returns: dictionary with geographic information
    """
    text_lower = text.lower()
    
    geo_info = {
        "city": None,
        "region": None,
        "country": None,
        "latitude": None,
        "longitude": None,
        "accuracy": "Unknown"
    }
    
    # Try to find known locations first (more accurate)
    for location, data in KNOWN_LOCATIONS.items():
        if location in text_lower:
            geo_info["city"] = location.title()
            geo_info["country"] = data["country"]
            geo_info["region"] = data["region"]
            geo_info["latitude"] = data["lat"]
            geo_info["longitude"] = data["lon"]
            geo_info["accuracy"] = "High"
            return geo_info
    
    # Use spaCy for Named Entity Recognition if available
    if nlp:
        doc = nlp(text)
        locations = [ent.text for ent in doc.ents if ent.label_ in ["GPE", "LOC"]]
        
        if locations:
            # Take the first location as primary
            primary_location = locations[0]
            geo_info["city"] = primary_location
            
            # Check if we can find it in our database
            if primary_location.lower() in KNOWN_LOCATIONS:
                data = KNOWN_LOCATIONS[primary_location.lower()]
                geo_info["country"] = data["country"]
                geo_info["region"] = data["region"]
                geo_info["latitude"] = data["lat"]
                geo_info["longitude"] = data["lon"]
                geo_info["accuracy"] = "High"
            else:
                # We found a location but don't have coordinates
                geo_info["accuracy"] = "Medium"
                
                # Try to identify country from context
                countries = ["USA", "Syria", "Turkey", "Japan", "China", "India", 
                           "Indonesia", "Philippines", "Mexico", "Pakistan", "Bangladesh"]
                for country in countries:
                    if country.lower() in text_lower:
                        geo_info["country"] = country
                        break
            
            # If multiple locations, second might be country/region
            if len(locations) > 1:
                if not geo_info["country"]:
                    geo_info["country"] = locations[1]
    
    # Fallback: Pattern matching for "between X and Y"
    between_pattern = r'between\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s+and\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)'
    between_match = re.search(between_pattern, text)
    if between_match and not geo_info["city"]:
        location1 = between_match.group(1).lower()
        location2 = between_match.group(2).lower()
        
        # Check if either location is in our database
        if location1 in KNOWN_LOCATIONS:
            data1 = KNOWN_LOCATIONS[location1]
            if location2 in KNOWN_LOCATIONS:
                data2 = KNOWN_LOCATIONS[location2]
                # Calculate midpoint
                geo_info["latitude"] = (data1["lat"] + data2["lat"]) / 2
                geo_info["longitude"] = (data1["lon"] + data2["lon"]) / 2
                geo_info["city"] = f"Between {location1.title()} and {location2.title()}"
                geo_info["country"] = data1["country"]
                geo_info["accuracy"] = "Medium"
            else:
                geo_info["city"] = location1.title()
                geo_info["country"] = data1["country"]
                geo_info["latitude"] = data1["lat"]
                geo_info["longitude"] = data1["lon"]
                geo_info["accuracy"] = "High"
    
    # Extract explicit coordinates if mentioned (rare but possible)
    coord_pattern = r'(\d+\.?\d*)\s*°?\s*[NS],?\s*(\d+\.?\d*)\s*°?\s*[EW]'
    coord_match = re.search(coord_pattern, text)
    if coord_match:
        geo_info["latitude"] = float(coord_match.group(1))
        geo_info["longitude"] = float(coord_match.group(2))
        geo_info["accuracy"] = "High"
    
    return geo_info