'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { Button } from '@/components/ui/Button';
import { BottomSheet } from '@/components/ui/BottomSheet';
import { Input } from '@/components/ui/Input';
import type { AnalyzeResult, DetectedFood, Food } from '@/types';
import { useToast } from '@/components/ui/Toast';

type MealType = 'breakfast' | 'lunch' | 'dinner' | 'snack';

export default function ResultsPage() {
  const router = useRouter();
  const { toast } = useToast();
  
  const [result, setResult] = useState<AnalyzeResult | null>(null);
  const [items, setItems] = useState<DetectedFood[]>([]);
  const [mealType, setMealType] = useState<MealType>('lunch');
  const [loading, setLoading] = useState(false);

  // Edit Item State
  const [editingIndex, setEditingIndex] = useState<number | null>(null);
  const [editName, setEditName] = useState('');
  const [editQty, setEditQty] = useState('');
  const [editItemCalories, setEditItemCalories] = useState(0);

  // Add Item State
  const [isAdding, setIsAdding] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<Food[]>([]);

  useEffect(() => {
    const data = sessionStorage.getItem('scanResult');
    if (data) {
      const parsed = JSON.parse(data) as AnalyzeResult;
      setResult(parsed);
      setItems(parsed.items);
    } else {
      router.replace('/');
    }
  }, [router]);

  // Determine optimal default meal type based on time
  useEffect(() => {
    const hour = new Date().getHours();
    if (hour < 11) setMealType('breakfast');
    else if (hour < 15) setMealType('lunch');
    else if (hour < 21) setMealType('dinner');
    else setMealType('snack');
  }, []);

  const totalCalories = items.reduce((sum, item) => sum + item.calories, 0);
  const totalProtein = items.reduce((sum, item) => sum + item.protein, 0);

  const getConfidenceColor = (conf: number) => {
    if (conf > 0.8) return 'bg-emerald-100 text-emerald-800';
    if (conf > 0.5) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const openEdit = (index: number) => {
    const item = items[index];
    setEditingIndex(index);
    setEditName(item.name);
    setEditQty(item.quantity_g.toString());
    setEditItemCalories(item.calories);
  };

  const saveEdit = () => {
    if (editingIndex === null) return;
    const qty = parseFloat(editQty) || 0;
    const item = items[editingIndex];
    const newCalories = Math.round((qty / 100) * item.calories_per_100g);
    const newProtein = Math.round((qty / 100) * item.protein_per_100g);
    
    const newItems = [...items];
    newItems[editingIndex] = {
      ...item,
      name: editName,
      quantity_g: qty,
      calories: newCalories,
      protein: newProtein,
      is_estimate: false // Verified by user
    };
    
    setItems(newItems);
    setEditingIndex(null);
  };

  const removeItem = (index: number) => {
    setItems(items.filter((_, i) => i !== index));
  };

  useEffect(() => {
    if (!searchQuery) {
      setSearchResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      try {
        const results = await api.searchFoods(searchQuery);
        setSearchResults(results);
      } catch (err) {}
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  const addFood = (food: Food) => {
    const qty = 100;
    const newItem: DetectedFood = {
      name: food.name,
      quantity_g: qty,
      confidence: 1,
      quantity_confidence: 1,
      is_estimate: false,
      bounding_box: null,
      calories_per_100g: food.calories_per_100g,
      protein_per_100g: food.protein_per_100g,
      carbs_per_100g: food.carbs_per_100g,
      fat_per_100g: food.fat_per_100g,
      food_id: food.id,
      calories: food.calories_per_100g,
      protein: food.protein_per_100g
    };
    setItems([...items, newItem]);
    setIsAdding(false);
    setSearchQuery('');
  };

  const handleConfirm = async () => {
    setLoading(true);
    try {
      await api.createMeal({
        meal_type: mealType,
        date: new Date().toISOString().split('T')[0],
        items: items.map(i => ({
          food_name: i.name,
          quantity_g: i.quantity_g,
          calories: i.calories,
          protein: i.protein,
          confidence: i.confidence,
          is_estimate: i.is_estimate
        }))
      });
      sessionStorage.removeItem('scanResult');
      toast('Meal logged successfully!', 'success');
      router.push('/');
    } catch (err: any) {
      toast(err.message || 'Failed to log meal', 'error');
      setLoading(false);
    }
  };

  if (!result) return <div className="max-w-app mx-auto p-4">Loading...</div>;

  return (
    <div className="max-w-app mx-auto pb-32 px-4 pt-6">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">Review Meal</h1>

      <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
        {['breakfast', 'lunch', 'dinner', 'snack'].map(type => (
          <button
            key={type}
            onClick={() => setMealType(type as MealType)}
            className={`px-4 py-2 rounded-full text-sm font-medium capitalize whitespace-nowrap transition-colors ${
              mealType === type ? 'bg-emerald-600 text-white' : 'bg-gray-200 text-gray-700'
            }`}
          >
            {type}
          </button>
        ))}
      </div>

      <div className="space-y-4 mb-6">
        {items.map((item, index) => (
          <div key={index} className="bg-white p-4 rounded-xl shadow-sm border border-gray-100 relative">
            <button 
              onClick={() => removeItem(index)}
              className="absolute top-4 right-4 text-gray-400 hover:text-red-500"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
            </button>
            
            <div className="flex justify-between items-start mb-2 pr-8">
              <div>
                <h3 className="font-bold text-gray-800">{item.name}</h3>
                <div className="flex items-center gap-2 mt-1">
                  <span className={`text-xs px-2 py-0.5 rounded-full ${getConfidenceColor(item.confidence)}`}>
                    {(item.confidence * 100).toFixed(0)}% match
                  </span>
                </div>
              </div>
            </div>
            
            <div className="mt-3 flex items-center justify-between">
              <button 
                onClick={() => openEdit(index)}
                className="flex items-center gap-1 text-emerald-600 font-medium bg-emerald-50 px-3 py-1 rounded-lg"
              >
                {item.quantity_g} g
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
              </button>
              <div className="text-right">
                <p className="font-semibold text-gray-900">{item.calories} kcal</p>
                <p className="text-xs text-gray-500">{item.protein} g protein</p>
              </div>
            </div>
            
            <div className="mt-2 text-xs text-gray-400 font-mono">
              {item.quantity_g}g × {item.calories_per_100g} kcal/100g = {item.calories} kcal
            </div>

            {item.is_estimate && (
              <p className="mt-3 text-xs text-amber-600 bg-amber-50 p-2 rounded flex items-center gap-1">
                <span>⚠</span> Quantity is an estimate. Tap weight to verify.
              </p>
            )}
          </div>
        ))}

        <Button 
          variant="secondary" 
          className="w-full border-dashed border-2 text-emerald-600 py-6"
          onClick={() => setIsAdding(true)}
        >
          + Add food item
        </Button>
      </div>

      <div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 p-4 pb-8 max-w-app mx-auto z-10 shadow-[0_-4px_6px_-1px_rgba(0,0,0,0.05)]">
        <div className="flex justify-between items-center mb-4 px-2">
          <div>
            <p className="text-sm text-gray-500">Total</p>
            <p className="text-xl font-bold text-gray-900">{totalCalories} kcal</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-500">Protein</p>
            <p className="text-xl font-bold text-emerald-700">{totalProtein} g</p>
          </div>
        </div>
        <div className="flex gap-3">
          <Button 
            variant="ghost" 
            className="flex-1 bg-gray-100" 
            onClick={() => { sessionStorage.removeItem('scanResult'); router.push('/'); }}
          >
            Discard
          </Button>
          <Button 
            className="flex-[2] bg-emerald-600 hover:bg-emerald-700 text-white" 
            loading={loading}
            onClick={handleConfirm}
          >
            Confirm & Log
          </Button>
        </div>
      </div>

      <BottomSheet open={editingIndex !== null} onClose={() => setEditingIndex(null)} title="Edit Item">
        {editingIndex !== null && (
          <div className="space-y-4 p-4 pb-8">
            <Input
              label="Food Name"
              value={editName}
              onChange={(e) => setEditName(e.target.value)}
            />
            <div className="flex gap-4">
              <Input
                label="Quantity (g)"
                type="number"
                value={editQty}
                onChange={(e) => {
                  setEditQty(e.target.value);
                  const qty = parseFloat(e.target.value) || 0;
                  setEditItemCalories(Math.round((qty / 100) * items[editingIndex].calories_per_100g));
                }}
              />
              <div className="flex-1 pt-6 text-right">
                <p className="text-sm text-gray-500">Calories</p>
                <p className="text-lg font-semibold text-gray-900">{editItemCalories} kcal</p>
              </div>
            </div>
            <Button className="w-full mt-4" onClick={saveEdit}>Save Changes</Button>
          </div>
        )}
      </BottomSheet>

      <BottomSheet open={isAdding} onClose={() => setIsAdding(false)} title="Search Food">
        <div className="p-4 pb-8 flex flex-col h-[60vh]">
          <Input
            placeholder="Search for food..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="mb-4"
          />
          <div className="flex-1 overflow-y-auto">
            {searchResults.map(food => (
              <button
                key={food.id}
                onClick={() => addFood(food)}
                className="w-full text-left p-3 border-b border-gray-100 hover:bg-gray-50"
              >
                <p className="font-medium">{food.name}</p>
                <p className="text-xs text-gray-500">{food.calories_per_100g} kcal / 100g</p>
              </button>
            ))}
            {searchQuery && searchResults.length === 0 && (
              <p className="text-center text-gray-500 mt-8">No results found</p>
            )}
          </div>
        </div>
      </BottomSheet>
    </div>
  );
}
