import pytest
import io
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_model_info():
    response = client.get("/api/model-info")
    assert response.status_code == 200
    assert "name" in response.json()

def test_analyze_food():
    # Create dummy image
    img = Image.new('RGB', (100, 100), color = 'red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_bytes = img_byte_arr.getvalue()

    response = client.post(
        "/api/analyze-food",
        files={"image": ("test.jpg", img_bytes, "image/jpeg")}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "items" in data
    assert "model_info" in data
    assert "processing_time_ms" in data
    
    assert len(data["items"]) >= 2
    for item in data["items"]:
        assert "name" in item
        assert "quantity_g" in item
        assert "confidence" in item
        assert "is_estimate" in item
        assert item["is_estimate"] is True
