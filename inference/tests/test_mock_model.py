import pytest
from PIL import Image
import io
from app.models.mock_model import MockFoodModel

@pytest.mark.asyncio
async def test_mock_model_returns_valid_result():
    model = MockFoodModel()
    
    # Create a dummy image
    img = Image.new('RGB', (100, 100), color = 'red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_bytes = img_byte_arr.getvalue()
    
    result = await model.detect_food(img_bytes)
    
    assert result.image_width == 100
    assert result.image_height == 100
    assert len(result.items) >= 2
    assert len(result.items) <= 5
    
    for item in result.items:
        assert isinstance(item.name, str)
        assert 0.7 <= item.confidence <= 0.98
        assert item.bounding_box is not None
        assert len(item.bounding_box) == 4
        assert item.area_fraction is not None
        assert item.area_fraction > 0

def test_mock_model_info():
    model = MockFoodModel()
    info = model.get_model_info()
    assert info["name"] == "mock-v1"
    assert "version" in info
