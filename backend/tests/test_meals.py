def test_create_meal(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    meal_data = {
        "meal_type": "breakfast",
        "date": "2023-01-01",
        "notes": "Test meal",
        "items": [
            {
                "food_id": None,
                "food_name": "Test Food",
                "quantity_g": 100,
                "quantity_display": 100,
                "quantity_unit": "g",
                "calories": 150,
                "protein": 10,
                "carbs": 20,
                "fat": 5
            }
        ]
    }
    response = client.post("/api/meals", json=meal_data, headers=headers)
    assert response.status_code == 200
    assert response.json()["meal_type"] == "breakfast"
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["food_name"] == "Test Food"

def test_get_meals(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    response = client.get("/api/meals/today", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
