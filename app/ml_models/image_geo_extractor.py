from PIL import Image
import piexif

def extract_location(image_path: str):
    """
    Extract geographic location from image EXIF data
    Returns: dictionary with location info or None
    """
    try:
        # Open image and get EXIF data
        image = Image.open(image_path)
        
        # Check if image has EXIF data
        if 'exif' not in image.info:
            return None
        
        exif_dict = piexif.load(image.info['exif'])
        
        # Extract GPS data if available
        gps_info = exif_dict.get('GPS', {})
        
        if not gps_info:
            return None
        
        # Extract latitude
        lat = None
        lon = None
        
        if piexif.GPSIFD.GPSLatitude in gps_info and piexif.GPSIFD.GPSLatitudeRef in gps_info:
            lat_data = gps_info[piexif.GPSIFD.GPSLatitude]
            lat_ref = gps_info[piexif.GPSIFD.GPSLatitudeRef].decode()
            
            # Convert to decimal degrees
            lat = convert_to_degrees(lat_data)
            if lat_ref == 'S':
                lat = -lat
        
        # Extract longitude
        if piexif.GPSIFD.GPSLongitude in gps_info and piexif.GPSIFD.GPSLongitudeRef in gps_info:
            lon_data = gps_info[piexif.GPSIFD.GPSLongitude]
            lon_ref = gps_info[piexif.GPSIFD.GPSLongitudeRef].decode()
            
            # Convert to decimal degrees
            lon = convert_to_degrees(lon_data)
            if lon_ref == 'W':
                lon = -lon
        
        if lat is not None and lon is not None:
            # Try to reverse geocode to get city/country
            # For now, we'll return coordinates with estimated accuracy
            geo_data = {
                'latitude': round(lat, 4),
                'longitude': round(lon, 4),
                'accuracy': 'High',
                'city': None,
                'region': None,
                'country': None
            }
            
            # Simple region estimation based on coordinates
            geo_data['country'] = estimate_country_from_coords(lat, lon)
            
            return geo_data
        
        return None
        
    except Exception as e:
        print(f"Error extracting EXIF location: {e}")
        return None


def convert_to_degrees(value):
    """
    Convert GPS coordinates to degrees in decimal format
    """
    d = float(value[0][0]) / float(value[0][1])
    m = float(value[1][0]) / float(value[1][1])
    s = float(value[2][0]) / float(value[2][1])
    
    return d + (m / 60.0) + (s / 3600.0)


def estimate_country_from_coords(lat: float, lon: float):
    """
    Simple estimation of country from coordinates
    This is a basic approximation - in production, use a proper geocoding service
    """
    # North America
    if 15 <= lat <= 72 and -168 <= lon <= -52:
        if lat > 49:
            return "Canada"
        elif 25 <= lat <= 49:
            return "USA"
        else:
            return "Mexico"
    
    # Europe
    elif 36 <= lat <= 71 and -10 <= lon <= 40:
        if 33 <= lat <= 42 and 25 <= lon <= 45:
            return "Turkey"
        else:
            return "Europe"
    
    # Middle East
    elif 12 <= lat <= 43 and 34 <= lon <= 63:
        if 32 <= lat <= 37 and 35 <= lon <= 42:
            return "Syria"
        else:
            return "Middle East"
    
    # Asia
    elif -11 <= lat <= 55 and 60 <= lon <= 180:
        if 20 <= lat <= 45 and 122 <= lon <= 153:
            return "Japan"
        elif -11 <= lat <= 6 and 95 <= lon <= 141:
            return "Indonesia"
        elif 5 <= lat <= 21 and 117 <= lon <= 126:
            return "Philippines"
        else:
            return "Asia"
    
    # South America
    elif -56 <= lat <= 13 and -82 <= lon <= -34:
        return "South America"
    
    # Africa
    elif -35 <= lat <= 37 and -18 <= lon <= 52:
        return "Africa"
    
    # Australia/Oceania
    elif -47 <= lat <= -10 and 113 <= lon <= 154:
        return "Australia"
    
    return "Unknown"