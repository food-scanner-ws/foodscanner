export interface User {
  id: number
  email: string
}

export interface Profile {
  id: number
  user_id: number
  daily_calorie_target: number
  daily_protein_target: number
  body_weight_kg: number | null
  height_cm: number | null
  age: number | null
  activity_level: 'sedentary' | 'light' | 'moderate' | 'active' | 'very_active'
  goal: 'maintain' | 'gain' | 'lose'
}

export interface Food {
  id: number
  name: string
  category: string
  serving_unit: string
  grams_per_unit: number
  calories_per_100g: number
  protein_per_100g: number
  carbs_per_100g: number
  fat_per_100g: number
  is_custom: boolean
}

export interface MealItem {
  id: number
  meal_id: number
  food_id: number | null
  food_name: string
  quantity_g: number
  quantity_display: string
  quantity_unit: string
  calories: number
  protein: number
  carbs: number
  fat: number
  confidence: number | null
  is_estimate: boolean
}

export interface Meal {
  id: number
  user_id: number
  meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack'
  date: string
  notes: string | null
  items: MealItem[]
  created_at: string
}

export interface DetectedFood {
  name: string
  quantity_g: number
  confidence: number
  quantity_confidence: number
  is_estimate: boolean
  bounding_box: number[] | null
  calories_per_100g: number
  protein_per_100g: number
  carbs_per_100g: number
  fat_per_100g: number
  food_id: number | null
  calories: number
  protein: number
}

export interface AnalyzeResult {
  items: DetectedFood[]
  model_info: {
    name: string
    version: string
  }
  processing_time_ms: number
}

export interface DailySummary {
  date: string
  total_calories: number
  total_protein: number
  total_carbs: number
  total_fat: number
  meals: Meal[]
  calorie_target: number
  protein_target: number
}

export interface WeeklySummary {
  start_date: string
  end_date: string
  daily_data: {
    date: string
    calories: number
    protein: number
  }[]
  total_calories: number
  total_protein: number
  avg_calories: number
  avg_protein: number
  days_tracked: number
  meals_logged: number
  calorie_target: number
  protein_target: number
}

export interface AuthResponse {
  access_token: string
  token_type: string
}

export interface MealCreateRequest {
  meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack'
  date: string
  items: {
    food_id?: number
    food_name: string
    quantity_g: number
    quantity_display?: string
    quantity_unit?: string
    calories: number
    protein: number
    carbs?: number
    fat?: number
    confidence?: number
    is_estimate?: boolean
  }[]
}
