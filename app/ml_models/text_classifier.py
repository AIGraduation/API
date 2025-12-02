from transformers import pipeline
import torch

# Load models once at startup
device = 0 if torch.cuda.is_available() else -1

# Binary classifier for disaster detection
disaster_detector = pipeline(
    "text-classification",
    model="distilbert-base-uncased-finetuned-sst-2-english",
    device=device
)

# Multi-class classifier for disaster type
disaster_type_classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
    device=device
)

# Disaster types
DISASTER_TYPES = [
    "Earthquake",
    "Flood",
    "Wildfire",
    "Storm",
    "Hurricane",
    "Landslide",
    "Drought"
]

def is_disaster(text: str):
    """
    Determine if text describes a natural disaster
    Returns: (bool, confidence_score)
    """
    # Keywords that strongly indicate disaster
    disaster_keywords = [
        'earthquake', 'flood', 'wildfire', 'fire', 'storm', 'hurricane',
        'landslide', 'drought', 'disaster', 'emergency', 'collapsed',
        'destroyed', 'damage', 'casualties', 'injured', 'killed', 'devastated',
        'evacuate', 'evacuation', 'rescue', 'relief', 'crisis'
    ]
    
    text_lower = text.lower()
    
    # Check for disaster keywords
    keyword_matches = sum(1 for keyword in disaster_keywords if keyword in text_lower)
    
    # Strong indicator: multiple disaster keywords
    if keyword_matches >= 2:
        return True, 0.95
    elif keyword_matches == 1:
        return True, 0.85
    else:
        # Use sentiment analysis as fallback (disasters typically have negative sentiment)
        result = disaster_detector(text)[0]
        if result['label'] == 'NEGATIVE' and result['score'] > 0.7:
            return True, 0.75
        else:
            return False, result['score']


def classify_disaster_type(text: str):
    """
    Classify the type of disaster from text
    Returns: (disaster_type, confidence_score)
    """
    result = disaster_type_classifier(
        text,
        candidate_labels=DISASTER_TYPES,
        multi_label=False
    )
    
    disaster_type = result['labels'][0]
    confidence = result['scores'][0]
    
    # Map Storm and Hurricane to Storm/Hurricane
    if disaster_type in ["Storm", "Hurricane"]:
        disaster_type = "Storm/Hurricane"
    
    return disaster_type, confidence