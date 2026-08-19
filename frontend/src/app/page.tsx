'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/lib/auth'
import { api } from '@/lib/api'
import { ProgressArc } from '@/components/ui/ProgressArc'
import { Button } from '@/components/ui/Button'
import { DashboardSkeleton } from '@/components/ui/Skeleton'
import { formatDate, formatCalories, formatProtein } from '@/lib/utils'
import type { DailySummary, Meal } from '@/types'

const MEAL_TYPES = ['breakfast', 'lunch', 'dinner', 'snack'] as const

export default function DashboardPage() {
  const router = useRouter()
  const { user, loading: authLoading } = useAuth()
  const [data, setData] = useState<DailySummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (authLoading) return
    if (!user) {
      router.push('/login')
      return
    }

    async function loadData() {
      try {
        setLoading(true)
        const res = await api.getDailyNutrition()
        setData(res)
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : 'Failed to load nutrition data'
        setError(message)
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [user, authLoading, router])

  if (authLoading || !user) return null
  if (loading) return <div className="max-w-app mx-auto pb-24"><DashboardSkeleton /></div>

  if (error) {
    return (
      <div className="max-w-app mx-auto px-5 pb-24 pt-20 text-center">
        <p className="text-red-600 mb-4">{error}</p>
        <Button onClick={() => window.location.reload()}>Retry</Button>
      </div>
    )
  }

  const calorieTarget = data?.calorie_target || 2500
  const proteinTarget = data?.protein_target || 120
  const totalCalories = data?.total_calories || 0
  const totalProtein = data?.total_protein || 0

  return (
    <div className="max-w-app mx-auto pb-24 px-5 pt-6">
      {/* Date */}
      <p className="text-center text-sm text-text-secondary mb-8">
        {formatDate(new Date())}
      </p>

      {/* Progress arcs */}
      <div className="flex justify-around items-start mb-10">
        <ProgressArc
          value={totalCalories}
          max={calorieTarget}
          color="#0D7C5F"
          label="left"
          unit="kcal"
          sublabel={`${formatCalories(totalCalories)} / ${formatCalories(calorieTarget)} kcal`}
        />
        <ProgressArc
          value={totalProtein}
          max={proteinTarget}
          color="#E07C3E"
          label="left"
          unit="g"
          sublabel={`${formatProtein(totalProtein)} / ${proteinTarget}g`}
        />
      </div>

      {/* Scan button */}
      <Button
        size="lg"
        className="w-full mb-10"
        onClick={() => router.push('/scan')}
        icon={
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z" />
            <circle cx="12" cy="13" r="3" />
          </svg>
        }
      >
        Scan Food
      </Button>

      {/* Today's meals */}
      <section>
        <h2 className="text-lg font-semibold text-text-primary mb-5">Today&apos;s Meals</h2>

        {(!data?.meals || data.meals.length === 0) ? (
          <div className="text-center py-12">
            <p className="text-text-secondary mb-1">No meals logged yet today</p>
            <p className="text-sm text-text-tertiary">Tap Scan Food to get started</p>
          </div>
        ) : (
          MEAL_TYPES.map((mealType) => {
            const mealsOfType = data!.meals.filter((m: Meal) => m.meal_type === mealType)
            if (mealsOfType.length === 0) return null

            const groupCalories = mealsOfType.reduce((sum, m) =>
              sum + m.items.reduce((s, i) => s + i.calories, 0), 0)
            const groupProtein = mealsOfType.reduce((sum, m) =>
              sum + m.items.reduce((s, i) => s + i.protein, 0), 0)

            return (
              <div key={mealType} className="mb-6">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-sm font-semibold text-text-secondary uppercase tracking-wide">
                    {mealType}
                  </h3>
                  <span className="text-xs text-text-tertiary">
                    {formatCalories(groupCalories)} kcal · {formatProtein(groupProtein)}g
                  </span>
                </div>

                <div className="bg-surface rounded-card py-1 shadow-card">
                  {mealsOfType.map(meal =>
                    meal.items.map(item => (
                      <div key={item.id} className="flex items-center py-3 px-4">
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-text-primary truncate">
                            {item.food_name}
                          </p>
                          <p className="text-xs text-text-tertiary">{item.quantity_g}g</p>
                        </div>
                        <div className="text-right ml-4">
                          <p className="text-sm font-medium text-text-primary">
                            {formatCalories(item.calories)} kcal
                          </p>
                          <p className="text-xs text-text-tertiary">
                            {formatProtein(item.protein)}g protein
                          </p>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )
          })
        )}
      </section>

      {/* Daily total */}
      {data && data.meals && data.meals.length > 0 && (
        <div className="mt-4 pt-4 border-t border-border flex justify-between text-sm">
          <span className="font-semibold text-text-primary">Daily Total</span>
          <span className="font-semibold text-text-primary">
            {formatCalories(totalCalories)} kcal · {formatProtein(totalProtein)}g protein
          </span>
        </div>
      )}
    </div>
  )
}
