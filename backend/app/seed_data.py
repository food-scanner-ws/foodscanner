from app.database import SessionLocal
from app.models.food import Food

INITIAL_FOODS = [
    {"name": "Rice", "category": "Grains", "serving_unit": "cup", "grams_per_unit": 150, "calories_per_100g": 130, "protein_per_100g": 2.7, "carbs_per_100g": 28, "fat_per_100g": 0.3},
    {"name": "Chapati", "category": "Breads", "serving_unit": "piece", "grams_per_unit": 40, "calories_per_100g": 297, "protein_per_100g": 9.8, "carbs_per_100g": 54, "fat_per_100g": 4.1},
    {"name": "Roti", "category": "Breads", "serving_unit": "piece", "grams_per_unit": 40, "calories_per_100g": 297, "protein_per_100g": 9.8, "carbs_per_100g": 54, "fat_per_100g": 4.1},
    {"name": "Dosa", "category": "Breakfast", "serving_unit": "piece", "grams_per_unit": 100, "calories_per_100g": 168, "protein_per_100g": 3.9, "carbs_per_100g": 29, "fat_per_100g": 3.7},
    {"name": "Idli", "category": "Breakfast", "serving_unit": "piece", "grams_per_unit": 50, "calories_per_100g": 132, "protein_per_100g": 3.9, "carbs_per_100g": 28, "fat_per_100g": 0.4},
    {"name": "Parotta", "category": "Breads", "serving_unit": "piece", "grams_per_unit": 80, "calories_per_100g": 326, "protein_per_100g": 7.5, "carbs_per_100g": 43, "fat_per_100g": 13.5},
    {"name": "Sambar", "category": "Curries", "serving_unit": "cup", "grams_per_unit": 200, "calories_per_100g": 66, "protein_per_100g": 3.2, "carbs_per_100g": 8, "fat_per_100g": 2.5},
    {"name": "Dal", "category": "Curries", "serving_unit": "cup", "grams_per_unit": 200, "calories_per_100g": 104, "protein_per_100g": 6.3, "carbs_per_100g": 15, "fat_per_100g": 2.1},
    {"name": "Curd", "category": "Dairy", "serving_unit": "cup", "grams_per_unit": 200, "calories_per_100g": 60, "protein_per_100g": 3.1, "carbs_per_100g": 4.5, "fat_per_100g": 3.2},
    {"name": "Yogurt", "category": "Dairy", "serving_unit": "cup", "grams_per_unit": 200, "calories_per_100g": 60, "protein_per_100g": 3.1, "carbs_per_100g": 4.5, "fat_per_100g": 3.2},
    {"name": "Paneer", "category": "Dairy", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 265, "protein_per_100g": 18.3, "carbs_per_100g": 1.2, "fat_per_100g": 20.8},
    {"name": "Soy Chunks", "category": "Proteins", "serving_unit": "cup", "grams_per_unit": 50, "calories_per_100g": 345, "protein_per_100g": 52.0, "carbs_per_100g": 33, "fat_per_100g": 0.5},
    {"name": "Soybeans", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 416, "protein_per_100g": 36.5, "carbs_per_100g": 30, "fat_per_100g": 19.9},
    {"name": "Chickpeas", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 164, "protein_per_100g": 8.9, "carbs_per_100g": 27, "fat_per_100g": 2.6},
    {"name": "Green Gram", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 105, "protein_per_100g": 7.0, "carbs_per_100g": 19, "fat_per_100g": 0.4},
    {"name": "Moong", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 105, "protein_per_100g": 7.0, "carbs_per_100g": 19, "fat_per_100g": 0.4},
    {"name": "Black Gram", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 105, "protein_per_100g": 7.5, "carbs_per_100g": 18, "fat_per_100g": 0.4},
    {"name": "Urad", "category": "Legumes", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 105, "protein_per_100g": 7.5, "carbs_per_100g": 18, "fat_per_100g": 0.4},
    {"name": "Peanut", "category": "Nuts", "serving_unit": "cup", "grams_per_unit": 50, "calories_per_100g": 567, "protein_per_100g": 25.8, "carbs_per_100g": 16, "fat_per_100g": 49.2},
    {"name": "Peanut Butter", "category": "Spreads", "serving_unit": "tbsp", "grams_per_unit": 16, "calories_per_100g": 588, "protein_per_100g": 25.0, "carbs_per_100g": 20, "fat_per_100g": 50},
    {"name": "Banana", "category": "Fruits", "serving_unit": "piece", "grams_per_unit": 118, "calories_per_100g": 89, "protein_per_100g": 1.1, "carbs_per_100g": 23, "fat_per_100g": 0.3},
    {"name": "Apple", "category": "Fruits", "serving_unit": "piece", "grams_per_unit": 182, "calories_per_100g": 52, "protein_per_100g": 0.3, "carbs_per_100g": 14, "fat_per_100g": 0.2},
    {"name": "Orange", "category": "Fruits", "serving_unit": "piece", "grams_per_unit": 131, "calories_per_100g": 47, "protein_per_100g": 0.9, "carbs_per_100g": 12, "fat_per_100g": 0.1},
    {"name": "Potato", "category": "Vegetables", "serving_unit": "piece", "grams_per_unit": 150, "calories_per_100g": 77, "protein_per_100g": 2.0, "carbs_per_100g": 17, "fat_per_100g": 0.1},
    {"name": "Mixed Vegetables", "category": "Vegetables", "serving_unit": "cup", "grams_per_unit": 100, "calories_per_100g": 65, "protein_per_100g": 2.6, "carbs_per_100g": 12, "fat_per_100g": 0.2},
    {"name": "Vegetable Curry", "category": "Curries", "serving_unit": "cup", "grams_per_unit": 200, "calories_per_100g": 85, "protein_per_100g": 2.5, "carbs_per_100g": 10, "fat_per_100g": 4},
    {"name": "Coconut", "category": "Fruits", "serving_unit": "cup", "grams_per_unit": 80, "calories_per_100g": 354, "protein_per_100g": 3.3, "carbs_per_100g": 15, "fat_per_100g": 33},
    {"name": "Tea with milk and sugar", "category": "Beverages", "serving_unit": "cup", "grams_per_unit": 150, "calories_per_100g": 37, "protein_per_100g": 0.7, "carbs_per_100g": 7, "fat_per_100g": 0.6},
    {"name": "Coffee with milk and sugar", "category": "Beverages", "serving_unit": "cup", "grams_per_unit": 150, "calories_per_100g": 42, "protein_per_100g": 0.8, "carbs_per_100g": 8, "fat_per_100g": 0.8},
    {"name": "Samosa", "category": "Snacks", "serving_unit": "piece", "grams_per_unit": 80, "calories_per_100g": 262, "protein_per_100g": 5.3, "carbs_per_100g": 24, "fat_per_100g": 17}
]

def seed_database():
    db = SessionLocal()
    try:
        if db.query(Food).count() == 0:
            for food_data in INITIAL_FOODS:
                food = Food(**food_data, is_custom=False)
                db.add(food)
            db.commit()
    finally:
        db.close()
