from ultralytics import YOLO
import torch

# Load YOLOv8 model
device = 0 if torch.cuda.is_available() else 'cpu'
model = YOLO('yolov8n.pt')  # Nano version for speed, we'll download on first run

# Disaster-related object classes that YOLO can detect
DISASTER_OBJECTS = {
    'person': 'affected_person',
    'car': 'damaged_vehicle',
    'truck': 'damaged_vehicle',
    'bus': 'damaged_vehicle',
    'building': 'damaged_building',
    'fire': 'fire',
    'smoke': 'smoke',
}

def detect_objects(image_path: str):
    """
    Detect disaster-related objects in image using YOLO
    Returns: list of detections with bounding boxes
    """
    try:
        # Run YOLO detection
        results = model(image_path, device=device, conf=0.25)
        
        detections = []
        
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                
                # Get class and confidence
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                class_name = model.names[class_id]
                
                # Map to disaster-related category
                disaster_class = DISASTER_OBJECTS.get(class_name, 'damaged_structure')
                
                detection = {
                    'class': disaster_class,
                    'original_class': class_name,
                    'confidence': round(confidence, 3),
                    'bbox': {
                        'x1': round(x1, 2),
                        'y1': round(y1, 2),
                        'x2': round(x2, 2),
                        'y2': round(y2, 2)
                    }
                }
                
                detections.append(detection)
        
        # Add damage interpretation
        detections = interpret_damage(detections)
        
        return detections
        
    except Exception as e:
        print(f"Error in object detection: {e}")
        return []


def interpret_damage(detections):
    """
    Interpret YOLO detections to identify disaster damage
    """
    # Count objects by type
    object_counts = {}
    for det in detections:
        obj_class = det['class']
        if obj_class in object_counts:
            object_counts[obj_class] += 1
        else:
            object_counts[obj_class] = 1
    
    # Create damage summary
    damage_items = []
    
    if 'affected_person' in object_counts:
        damage_items.append({
            'class': 'affected_people',
            'original_class': 'person',
            'confidence': 0.80,
            'count': object_counts['affected_person'],
            'bbox': None
        })
    
    if 'damaged_vehicle' in object_counts:
        damage_items.append({
            'class': 'damaged_vehicles',
            'original_class': 'vehicle',
            'confidence': 0.75,
            'count': object_counts['damaged_vehicle'],
            'bbox': None
        })
    
    # Add original detections
    for det in detections:
        det['count'] = 1
        damage_items.append(det)
    
    return damage_items


def count_damage_objects(detections):
    """
    Count specific types of damage objects
    """
    counts = {
        'collapsed_buildings': 0,
        'damaged_vehicles': 0,
        'affected_people': 0,
        'fire_zones': 0,
        'total_objects': len(detections)
    }
    
    for det in detections:
        obj_class = det['class']
        
        if 'building' in obj_class or 'structure' in obj_class:
            counts['collapsed_buildings'] += 1
        elif 'vehicle' in obj_class:
            counts['damaged_vehicles'] += 1
        elif 'person' in obj_class or 'people' in obj_class:
            counts['affected_people'] += 1
        elif 'fire' in obj_class:
            counts['fire_zones'] += 1
    
    return counts