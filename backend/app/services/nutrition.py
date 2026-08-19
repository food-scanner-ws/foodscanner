def calculate_nutrition(quantity_g: float, per_100g_value: float) -> float:
    return (quantity_g / 100.0) * per_100g_value

def calculate_item_nutrition(quantity_g: float, food) -> dict:
    return {
        "calories": calculate_nutrition(quantity_g, food.calories_per_100g),
        "protein": calculate_nutrition(quantity_g, food.protein_per_100g),
        "carbs": calculate_nutrition(quantity_g, food.carbs_per_100g),
        "fat": calculate_nutrition(quantity_g, food.fat_per_100g)
    }
