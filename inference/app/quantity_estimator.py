from typing import List
from .models.base import DetectedFood
from .schemas import AnalyzedFoodItem

# Base portion sizes and density factors
# category: (default_portion_g, density_factor_g_per_cm2, is_count_based)
FOOD_PROPERTIES = {
    "rice": (180.0, 1.2, False),
    "chapati": (40.0, 1.0, True),  # per piece
    "dal": (120.0, 1.5, False),
    "paneer": (150.0, 1.8, False),
    "dosa": (80.0, 0.8, True),
    "idli": (50.0, 1.0, True),
    "sambar": (150.0, 1.5, False),
    "biryani": (250.0, 1.3, False),
    "naan": (80.0, 1.0, True),
    "samosa": (60.0, 1.4, True),
}

class QuantityEstimator:
    def __init__(self):
        # Assume an average Indian plate area as reference when no object is provided
        self.avg_plate_area_cm2 = 3.14159 * (12.5 ** 2) # 25cm diameter plate

    def estimate(self, items: List[DetectedFood]) -> List[AnalyzedFoodItem]:
        analyzed_items = []
        
        for item in items:
            props = FOOD_PROPERTIES.get(item.name)
            if not props:
                # Fallback for unknown foods
                default_g = 100.0
                density = 1.0
                is_count = False
            else:
                default_g, density, is_count = props

            quantity_g = default_g
            quantity_confidence = 0.5
            is_estimate = True

            if item.area_fraction is not None:
                if is_count:
                    # Heuristic: area fraction maps roughly to pieces
                    pieces = max(1, round(item.area_fraction * 10))
                    quantity_g = pieces * default_g
                    quantity_confidence = 0.7
                else:
                    # Estimate volume/weight based on area on plate
                    estimated_area_cm2 = item.area_fraction * self.avg_plate_area_cm2
                    # Rough thickness heuristic (e.g. 2cm)
                    estimated_volume_cm3 = estimated_area_cm2 * 2.0
                    quantity_g = estimated_volume_cm3 * density
                    quantity_confidence = 0.6
            
            # Cap extreme values
            quantity_g = min(max(quantity_g, 10.0), 1000.0)

            analyzed_items.append(AnalyzedFoodItem(
                name=item.name,
                quantity_g=round(quantity_g, 1),
                confidence=round(item.confidence, 2),
                quantity_confidence=quantity_confidence,
                is_estimate=is_estimate,
                bounding_box=item.bounding_box
            ))

        return analyzed_items
