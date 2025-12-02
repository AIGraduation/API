from PIL import Image
import torch

def estimate_severity(image_path: str, disaster_type: str, detections: list):
    """
    Estimate severity of disaster from image
    Returns: (severity_score, severity_category)
    """
    try:
        # Base severity score
        severity_score = 50.0
        
        # Factor 1: Number of detected damage objects
        num_detections = len(detections)
        
        if num_detections > 20:
            severity_score += 30
        elif num_detections > 10:
            severity_score += 20
        elif num_detections > 5:
            severity_score += 10
        
        # Factor 2: Type of objects detected
        for det in detections:
            obj_class = det.get('class', '')
            confidence = det.get('confidence', 0)
            
            # High severity indicators
            if 'collapsed' in obj_class or 'destroyed' in obj_class:
                severity_score += 5 * confidence
            elif 'building' in obj_class or 'structure' in obj_class:
                severity_score += 3 * confidence
            elif 'fire' in obj_class:
                severity_score += 4 * confidence
            elif 'vehicle' in obj_class:
                severity_score += 2 * confidence
            elif 'person' in obj_class or 'people' in obj_class:
                severity_score += 3 * confidence
        
        # Factor 3: Image characteristics
        image = Image.open(image_path).convert('RGB')
        img_tensor = torch.tensor(image).float()
        
        # Check darkness (smoke, fire, storm)
        avg_brightness = img_tensor.mean()
        if avg_brightness < 80:
            severity_score += 15
        elif avg_brightness < 120:
            severity_score += 8
        
        # Check color intensity (fire = red, flood = blue)
        if len(img_tensor.shape) == 3:
            red_mean = img_tensor[:, :, 0].mean()
            blue_mean = img_tensor[:, :, 2].mean()
            
            if disaster_type == "Wildfire" and red_mean > 150:
                severity_score += 20
            elif disaster_type == "Flood" and blue_mean > 150:
                severity_score += 15
        
        # Factor 4: Disaster-specific adjustments
        if disaster_type == "Earthquake":
            # Look for structural damage indicators
            building_detections = [d for d in detections if 'building' in d.get('class', '').lower()]
            severity_score += len(building_detections) * 4
        
        elif disaster_type == "Wildfire":
            # Look for fire/smoke
            fire_detections = [d for d in detections if 'fire' in d.get('class', '').lower()]
            severity_score += len(fire_detections) * 5
        
        elif disaster_type == "Flood":
            # Extensive water = higher severity
            if blue_mean > 160:
                severity_score += 18
        
        elif disaster_type == "Storm/Hurricane":
            # Dark skies + damage
            if avg_brightness < 100:
                severity_score += 12
        
        # Cap between 0-100
        severity_score = max(0, min(100, severity_score))
        
        # Determine category
        if severity_score >= 85:
            severity_category = "Catastrophic"
        elif severity_score >= 70:
            severity_category = "High"
        elif severity_score >= 50:
            severity_category = "Medium"
        else:
            severity_category = "Low"
        
        return round(severity_score, 2), severity_category
        
    except Exception as e:
        print(f"Error estimating severity: {e}")
        return 65.0, "Medium"