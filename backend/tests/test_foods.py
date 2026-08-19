def test_create_custom_food(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    food_data = {
        "name": "My Custom Salad",
        "category": "Salads",
        "serving_unit": "bowl",
        "grams_per_unit": 300,
        "calories_per_100g": 50,
        "protein_per_100g": 1.5,
        "carbs_per_100g": 10,
        "fat_per_100g": 0.5
    }
    response = client.post("/api/foods", json=food_data, headers=headers)
    assert response.status_code == 200
    assert response.json()["name"] == "My Custom Salad"
    assert response.json()["is_custom"] == True

def test_search_foods(client, test_user):
    headers = {"Authorization": f"Bearer {test_user['token']}"}
    response = client.get("/api/foods/search?q=Rice", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
