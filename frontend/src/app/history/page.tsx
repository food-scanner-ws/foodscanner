'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { Button } from '@/components/ui/Button';
import { formatDate } from '@/lib/utils';
import type { Meal } from '@/types';

export default function HistoryPage() {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [meals, setMeals] = useState<Meal[]>([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState<'Day'|'Week'|'Month'>('Day');

  // Basic calendar logic for current month
  const getDaysInMonth = (year: number, month: number) => new Date(year, month + 1, 0).getDate();
  const getFirstDayOfMonth = (year: number, month: number) => {
    let day = new Date(year, month, 1).getDay();
    return day === 0 ? 6 : day - 1; // Make Monday 0, Sunday 6
  };

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();
  const daysInMonth = getDaysInMonth(year, month);
  const firstDay = getFirstDayOfMonth(year, month);

  useEffect(() => {
    const fetchHistory = async () => {
      setLoading(true);
      try {
        const start = new Date(year, month, 1).toISOString().split('T')[0];
        const end = new Date(year, month + 1, 0).toISOString().split('T')[0];
        const data = await api.getMealHistory(start, end);
        setMeals(Array.isArray(data) ? data : []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, [year, month]);

  const prevMonth = () => setCurrentDate(new Date(year, month - 1, 1));
  const nextMonth = () => setCurrentDate(new Date(year, month + 1, 1));

  const selectedDateString = selectedDate.toISOString().split('T')[0];
  const dayMeals = meals.filter(m => m.date === selectedDateString);

  // Helper to check if a day has meals
  const hasMeals = (day: number) => {
    const dStr = new Date(year, month, day).toISOString().split('T')[0];
    return meals.some(m => m.date === dStr);
  };

  return (
    <div className="max-w-app mx-auto pb-24 px-4 pt-6">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">History</h1>

      <div className="flex justify-between items-center mb-4">
        <button onClick={prevMonth} className="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m15 18-6-6 6-6"/></svg>
        </button>
        <h2 className="text-lg font-medium">
          {currentDate.toLocaleString('default', { month: 'long', year: 'numeric' })}
        </h2>
        <button onClick={nextMonth} className="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m9 18 6-6-6-6"/></svg>
        </button>
      </div>

      <div className="bg-white rounded-xl shadow-sm p-4 mb-6">
        <div className="grid grid-cols-7 gap-1 text-center text-xs text-gray-400 mb-2 font-medium">
          {['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((d, i) => <div key={i}>{d}</div>)}
        </div>
        <div className="grid grid-cols-7 gap-1 text-center text-sm">
          {Array.from({ length: firstDay }).map((_, i) => <div key={`empty-${i}`} />)}
          {Array.from({ length: daysInMonth }).map((_, i) => {
            const day = i + 1;
            const dateObj = new Date(year, month, day);
            const isSelected = selectedDate.getDate() === day && selectedDate.getMonth() === month;
            const isToday = new Date().getDate() === day && new Date().getMonth() === month && new Date().getFullYear() === year;
            
            return (
              <button
                key={day}
                onClick={() => setSelectedDate(dateObj)}
                className={`relative h-10 w-full flex items-center justify-center rounded-full transition-colors ${
                  isSelected ? 'bg-emerald-600 text-white font-medium' :
                  isToday ? 'border border-emerald-500 text-emerald-700' :
                  'text-gray-700 hover:bg-gray-100'
                }`}
              >
                {day}
                {hasMeals(day) && !isSelected && (
                  <div className="absolute bottom-1 w-1 h-1 rounded-full bg-emerald-500" />
                )}
                {hasMeals(day) && isSelected && (
                  <div className="absolute bottom-1 w-1 h-1 rounded-full bg-white" />
                )}
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex gap-2 mb-6">
        {['Day', 'Week', 'Month'].map(f => (
          <button
            key={f}
            onClick={() => setFilter(f as any)}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
              filter === f ? 'bg-emerald-100 text-emerald-800' : 'bg-gray-200 text-gray-600'
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        <h3 className="font-medium text-gray-800">{formatDate(selectedDate)}</h3>
        
        {loading ? (
          <div className="text-center py-8 text-gray-500">Loading...</div>
        ) : dayMeals.length === 0 ? (
          <div className="text-center py-10 bg-white rounded-lg shadow-sm border border-gray-100">
            <p className="text-gray-500">No meals logged on this day</p>
          </div>
        ) : (
          dayMeals.map(meal => (
            <div key={meal.id} className="bg-white rounded-lg shadow-sm p-4">
              <h4 className="capitalize font-medium text-emerald-800 mb-3 pb-2 border-b border-gray-100">{meal.meal_type}</h4>
              <div className="space-y-3">
                {meal.items.map(item => (
                  <div key={item.id} className="flex justify-between items-center text-sm">
                    <span className="flex-1 text-gray-800 font-medium">{item.food_name}</span>
                    <span className="w-16 text-center text-gray-500">{item.quantity_g}g</span>
                    <span className="w-24 text-right text-gray-600">
                      {item.calories} kcal<br/>
                      <span className="text-xs text-gray-400">{item.protein}g</span>
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
