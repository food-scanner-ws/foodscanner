import type { Meal, MealItem, MealCreateRequest, Profile, Food, DailySummary, WeeklySummary, AnalyzeResult } from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiClient {
  private getToken(): string | null {
    if (typeof window === 'undefined') return null
    return localStorage.getItem('token')
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken()
    const headers: Record<string, string> = {
      ...(options.headers as Record<string, string> || {}),
    }

    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    if (!(options.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json'
    }

    const response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers,
    })

    if (response.status === 401 && !path.startsWith('/api/auth/')) {
      localStorage.removeItem('token')
      window.location.href = '/login'
      throw new Error('Unauthorized')
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }))
      let message = 'Request failed'
      if (typeof error.detail === 'string') {
        message = error.detail
      } else if (Array.isArray(error.detail)) {
        message = error.detail.map((e: { msg?: string }) => e.msg || String(e)).join('. ')
      }
      throw new Error(message)
    }

    return response.json()
  }

  // Auth
  async login(email: string, password: string) {
    const formData = new URLSearchParams()
    formData.append('username', email)
    formData.append('password', password)
    return this.request<{ access_token: string; token_type: string }>('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: formData.toString(),
    })
  }

  async register(email: string, password: string) {
    return this.request<{ id: number; email: string }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
  }

  async getMe() {
    return this.request<{ id: number; email: string }>('/api/auth/me')
  }

  // Meals
  async getTodayMeals() {
    return this.request<Meal[]>('/api/meals/today')
  }

  async getMealHistory(startDate: string, endDate: string) {
    return this.request<Meal[]>(`/api/meals/history?start_date=${startDate}&end_date=${endDate}`)
  }

  async createMeal(data: MealCreateRequest) {
    return this.request<Meal>('/api/meals', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async deleteMeal(id: number) {
    return this.request<void>(`/api/meals/${id}`, { method: 'DELETE' })
  }

  async updateMealItem(mealId: number, itemId: number, data: Partial<MealItem>) {
    return this.request<MealItem>(`/api/meals/${mealId}/items/${itemId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  }

  async deleteMealItem(mealId: number, itemId: number) {
    return this.request<void>(`/api/meals/${mealId}/items/${itemId}`, { method: 'DELETE' })
  }

  // Nutrition
  async getDailyNutrition(date?: string) {
    const params = date ? `?date=${date}` : ''
    return this.request<DailySummary>(`/api/nutrition/daily${params}`)
  }

  async getWeeklyNutrition(startDate?: string) {
    const params = startDate ? `?start_date=${startDate}` : ''
    return this.request<WeeklySummary>(`/api/nutrition/weekly${params}`)
  }

  // Profile
  async getProfile() {
    return this.request<Profile>('/api/profile')
  }

  async updateProfile(data: Partial<Profile>) {
    return this.request<Profile>('/api/profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  }

  async setupProfile(data: {
    body_weight_kg: number
    height_cm: number
    age: number
    activity_level: string
    goal: string
  }) {
    return this.request<Profile & { calculated_targets: Record<string, number> }>('/api/profile/setup', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async getWeightProjection() {
    return this.request<{
      projections: { week: number; projected_kg: number; target_kg: number }[]
      current_weight_kg: number
      avg_daily_calories: number
      tdee: number
      days_tracked: number
    }>('/api/profile/weight-projection')
  }

  // Food
  async searchFoods(query: string) {
    return this.request<Food[]>(`/api/foods/search?q=${encodeURIComponent(query)}`)
  }

  // Analyze
  async analyzeFood(image: Blob, referenceObject: boolean = false) {
    const formData = new FormData()
    formData.append('image', image, 'capture.jpg')
    return this.request<AnalyzeResult>(`/api/analyze-food?reference_object=${referenceObject}`, {
      method: 'POST',
      body: formData,
    })
  }
}

export const api = new ApiClient()
