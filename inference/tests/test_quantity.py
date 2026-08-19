import pytest
from app.quantity_estimator import QuantityEstimator
from app.models.base import DetectedFood

def test_quantity_estimator_known_food():
    estimator = QuantityEstimator()
    items = [
        DetectedFood(name="rice", confidence=0.9, bounding_box=[0,0,1,1], area_fraction=0.5),
        DetectedFood(name="chapati", confidence=0.9, bounding_box=[0,0,1,1], area_fraction=0.2) # ~2 pieces
    ]
    
    analyzed = estimator.estimate(items)
    
    assert len(analyzed) == 2
    
    rice = next(item for item in analyzed if item.name == "rice")
    assert rice.quantity_g > 100  # volume based
    assert rice.is_estimate is True
    
    chapati = next(item for item in analyzed if item.name == "chapati")
    assert chapati.quantity_g == 80.0  # 2 pieces * 40g

def test_quantity_estimator_unknown_food():
    estimator = QuantityEstimator()
    items = [
        DetectedFood(name="unknown item", confidence=0.5, bounding_box=[0,0,1,1], area_fraction=0.3)
    ]
    
    analyzed = estimator.estimate(items)
    
    assert len(analyzed) == 1
    assert analyzed[0].quantity_g > 0
    assert analyzed[0].quantity_confidence == 0.6
