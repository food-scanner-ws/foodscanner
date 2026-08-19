from rapidfuzz import process, fuzz
from typing import List, Tuple
from .models.base import DetectedFood

# Map synonyms and variations to standard names
SYNONYM_MAP = {
    "chapathi": "chapati",
    "roti": "chapati",
    "phulka": "chapati",
    "dhal": "dal",
    "daal": "dal",
    "cottage cheese": "paneer",
    "curd": "yogurt",
    "dahi": "yogurt",
    "brinjal": "eggplant",
    "baingan": "eggplant",
    "bhindi": "okra",
    "lady finger": "okra",
    "chana": "chickpea",
    "chole": "chickpea",
    "mutton": "goat"
}

# Standard food database for fuzzy matching
STANDARD_FOODS = [
    "rice", "chapati", "dal", "paneer", "yogurt", "eggplant",
    "okra", "chickpea", "goat", "chicken", "fish", "dosa",
    "idli", "sambar", "rasam", "upma", "poha", "paratha",
    "naan", "biryani", "pulao", "khichdi", "samosa", "pakora"
]

class FoodClassifier:
    def classify_items(self, items: List[DetectedFood]) -> List[DetectedFood]:
        classified_items = []
        for item in items:
            name_lower = item.name.lower().strip()
            
            # 1. Exact or synonym match
            if name_lower in SYNONYM_MAP:
                standard_name = SYNONYM_MAP[name_lower]
                confidence_multiplier = 1.0
            elif name_lower in STANDARD_FOODS:
                standard_name = name_lower
                confidence_multiplier = 1.0
            else:
                # 2. Fuzzy match
                match = process.extractOne(
                    name_lower, 
                    STANDARD_FOODS, 
                    scorer=fuzz.WRatio
                )
                if match and match[1] >= 80: # Score threshold
                    standard_name = match[0]
                    confidence_multiplier = match[1] / 100.0
                else:
                    standard_name = name_lower # Keep original if no good match
                    confidence_multiplier = 0.8 # Lower confidence for unknown
            
            # Create new detected food with adjusted properties
            classified_items.append(DetectedFood(
                name=standard_name,
                confidence=item.confidence * confidence_multiplier,
                bounding_box=item.bounding_box,
                area_fraction=item.area_fraction
            ))
            
        return classified_items
