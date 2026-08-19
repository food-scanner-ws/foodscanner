from datetime import date
from app.services.nutrition import calculate_nutrition

def test_calculate_nutrition():
    # 200g of food that has 150 cals per 100g -> 300 cals
    assert calculate_nutrition(200, 150) == 300
    assert calculate_nutrition(50, 10) == 5

def test_get_daily_nutrition(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    meal_data = {
        "meal_type": "lunch",
        "date": date.today().isoformat(),
        "items": [
            {
                "food_name": "Test",
                "quantity_g": 100,
                "quantity_display": 100,
                "quantity_unit": "g",
                "calories": 250,
                "protein": 20,
                "carbs": 10,
                "fat": 5
            }
        ]
    }
    client.post("/api/meals", json=meal_data, headers=headers)
    
    response = client.get(f"/api/nutrition/daily?date={date.today().isoformat()}", headers=headers)
    assert response.status_code == 200
    assert response.json()["total_calories"] == 250
    assert response.json()["total_protein"] == 20
