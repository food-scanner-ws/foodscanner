'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { useAuth } from '@/lib/auth';
import { Input } from '@/components/ui/Input';
import { Button } from '@/components/ui/Button';
import { useToast } from '@/components/ui/Toast';
import type { Profile } from '@/types';

export default function SettingsPage() {
  const router = useRouter();
  const { logout } = useAuth();
  const { toast } = useToast();
  
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    async function loadProfile() {
      try {
        const data = await api.getProfile();
        setProfile(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadProfile();
  }, []);

  const handleChange = (field: keyof Profile, value: any) => {
    if (!profile) return;
    setProfile({ ...profile, [field]: value });
  };

  const handleSave = async () => {
    if (!profile) return;
    setSaving(true);
    try {
      await api.updateProfile(profile);
      toast('Profile updated successfully!', 'success');
    } catch (err: any) {
      toast(err.message || 'Failed to update profile', 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;
  if (!profile) return <div className="p-8 text-center text-red-500">Failed to load profile.</div>;

  return (
    <div className="max-w-app mx-auto pb-24 px-4 pt-6">
      <h1 className="text-2xl font-bold text-gray-800 mb-8">Settings</h1>

      <div className="space-y-8">
        <section>
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">Nutrition Targets</h2>
          <div className="bg-white rounded-xl shadow-sm p-4 space-y-4 border border-gray-100">
            <Input
              label="Daily Calorie Target (kcal)"
              type="number"
              step="50"
              value={profile.daily_calorie_target}
              onChange={(e) => handleChange('daily_calorie_target', parseInt(e.target.value))}
            />
            <Input
              label="Daily Protein Target (g)"
              type="number"
              step="5"
              value={profile.daily_protein_target}
              onChange={(e) => handleChange('daily_protein_target', parseInt(e.target.value))}
            />
          </div>
        </section>

        <section>
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">Body Metrics</h2>
          <div className="bg-white rounded-xl shadow-sm p-4 space-y-4 border border-gray-100">
            <div className="flex gap-4">
              <Input
                label="Weight (kg)"
                type="number"
                step="0.1"
                value={profile.body_weight_kg || ''}
                onChange={(e) => handleChange('body_weight_kg', parseFloat(e.target.value))}
              />
              <Input
                label="Height (cm)"
                type="number"
                value={profile.height_cm || ''}
                onChange={(e) => handleChange('height_cm', parseInt(e.target.value))}
              />
            </div>
            <Input
              label="Age"
              type="number"
              value={profile.age || ''}
              onChange={(e) => handleChange('age', parseInt(e.target.value))}
            />
          </div>
        </section>

        <section>
          <h2 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">Activity & Goal</h2>
          <div className="bg-white rounded-xl shadow-sm p-4 space-y-4 border border-gray-100">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Activity Level</label>
              <select
                className="w-full bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-emerald-500 outline-none transition-all"
                value={profile.activity_level}
                onChange={(e) => handleChange('activity_level', e.target.value)}
              >
                <option value="sedentary">Sedentary</option>
                <option value="light">Lightly Active</option>
                <option value="moderate">Moderately Active</option>
                <option value="active">Active</option>
                <option value="very_active">Very Active</option>
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Goal</label>
              <div className="flex flex-col gap-2">
                {['lose', 'maintain', 'gain'].map((goal) => (
                  <label key={goal} className="flex items-center gap-2 text-sm text-gray-700">
                    <input
                      type="radio"
                      name="goal"
                      value={goal}
                      checked={profile.goal === goal}
                      onChange={(e) => handleChange('goal', e.target.value)}
                      className="accent-emerald-600"
                    />
                    <span className="capitalize">{goal} weight</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </section>

        <div className="space-y-4 pt-4">
          <Button 
            className="w-full bg-emerald-600 hover:bg-emerald-700 text-white" 
            size="lg"
            loading={saving}
            onClick={handleSave}
          >
            Save Changes
          </Button>
          
          <Button 
            variant="ghost" 
            className="w-full text-red-600 hover:bg-red-50" 
            onClick={handleLogout}
          >
            Logout
          </Button>
        </div>
      </div>
    </div>
  );
}
