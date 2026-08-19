'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { api } from '@/lib/api';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import Link from 'next/link';

type Step = 'credentials' | 'profile' | 'targets';

const ACTIVITY_OPTIONS = [
  { value: 'sedentary', label: 'Sedentary', desc: 'Little or no exercise' },
  { value: 'light', label: 'Light', desc: 'Exercise 1–3 days/week' },
  { value: 'moderate', label: 'Moderate', desc: 'Exercise 3–5 days/week' },
  { value: 'active', label: 'Active', desc: 'Hard exercise 6–7 days/week' },
  { value: 'very_active', label: 'Very Active', desc: 'Intense daily training' },
];

const GOAL_OPTIONS = [
  { value: 'lose', label: 'Lose Weight', desc: '~0.45 kg/week', icon: '↘' },
  { value: 'maintain', label: 'Maintain', desc: 'Stay at current weight', icon: '→' },
  { value: 'gain', label: 'Gain Weight', desc: '~0.35 kg/week', icon: '↗' },
];

export default function RegisterPage() {
  const router = useRouter();
  const { login } = useAuth();
  const [step, setStep] = useState<Step>('credentials');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Step 1: Credentials
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  // Step 2: Profile
  const [weight, setWeight] = useState('');
  const [height, setHeight] = useState('');
  const [age, setAge] = useState('');
  const [activityLevel, setActivityLevel] = useState('moderate');
  const [goal, setGoal] = useState('maintain');

  // Step 3: Calculated targets
  const [targets, setTargets] = useState<{ daily_calorie_target: number; daily_protein_target: number; bmr: number; tdee: number } | null>(null);

  const handleCredentials = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    setLoading(true);
    try {
      await api.register(email, password);
      await login(email, password);
      setStep('profile');
    } catch (err: any) {
      setError(err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  const handleProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    const w = parseFloat(weight);
    const h = parseFloat(height);
    const a = parseInt(age);

    if (!w || w < 20 || w > 300) { setError('Enter a valid weight (20–300 kg)'); return; }
    if (!h || h < 100 || h > 250) { setError('Enter a valid height (100–250 cm)'); return; }
    if (!a || a < 10 || a > 100) { setError('Enter a valid age (10–100)'); return; }

    setLoading(true);
    try {
      const result = await api.setupProfile({
        body_weight_kg: w,
        height_cm: h,
        age: a,
        activity_level: activityLevel,
        goal,
      });
      setTargets(result.calculated_targets as any);
      setStep('targets');
    } catch (err: any) {
      setError(err.message || 'Failed to save profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-app mx-auto min-h-screen flex flex-col justify-center px-6 bg-background">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-emerald mb-1">FoodScanner</h1>
        <p className="text-text-secondary text-sm">
          {step === 'credentials' && 'Create your account'}
          {step === 'profile' && 'Tell us about yourself'}
          {step === 'targets' && 'Your personalized targets'}
        </p>
      </div>

      {/* Progress dots */}
      <div className="flex justify-center gap-2 mb-8">
        {['credentials', 'profile', 'targets'].map((s, i) => (
          <div
            key={s}
            className={`w-2 h-2 rounded-full transition-colors ${
              s === step ? 'bg-emerald' : i < ['credentials', 'profile', 'targets'].indexOf(step) ? 'bg-emerald/40' : 'bg-gray-300'
            }`}
          />
        ))}
      </div>

      {/* Step 1: Credentials */}
      {step === 'credentials' && (
        <form onSubmit={handleCredentials} className="space-y-5">
          <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Input label="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          <Input label="Confirm Password" type="password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} required />

          {error && <p className="text-red-500 text-sm text-center">{error}</p>}

          <Button type="submit" className="w-full" loading={loading} size="lg">
            Continue
          </Button>

          <div className="text-center text-sm">
            <Link href="/login" className="text-emerald font-medium hover:underline">
              Already have an account? Login
            </Link>
          </div>
        </form>
      )}

      {/* Step 2: Body Profile */}
      {step === 'profile' && (
        <form onSubmit={handleProfile} className="space-y-5">
          <div className="grid grid-cols-2 gap-4">
            <Input label="Weight (kg)" type="number" value={weight} onChange={(e) => setWeight(e.target.value)} required />
            <Input label="Height (cm)" type="number" value={height} onChange={(e) => setHeight(e.target.value)} required />
          </div>
          <Input label="Age" type="number" value={age} onChange={(e) => setAge(e.target.value)} required />

          {/* Activity Level */}
          <div>
            <label className="block text-sm font-medium text-text-primary mb-2">Activity Level</label>
            <div className="space-y-2">
              {ACTIVITY_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => setActivityLevel(opt.value)}
                  className={`w-full text-left p-3 rounded-card transition-all ${
                    activityLevel === opt.value
                      ? 'bg-emerald-light ring-2 ring-emerald'
                      : 'bg-surface shadow-card'
                  }`}
                >
                  <span className="font-medium text-sm text-text-primary">{opt.label}</span>
                  <span className="text-xs text-text-secondary ml-2">{opt.desc}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Goal */}
          <div>
            <label className="block text-sm font-medium text-text-primary mb-2">Goal</label>
            <div className="grid grid-cols-3 gap-3">
              {GOAL_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => setGoal(opt.value)}
                  className={`p-3 rounded-card text-center transition-all ${
                    goal === opt.value
                      ? 'bg-emerald-light ring-2 ring-emerald'
                      : 'bg-surface shadow-card'
                  }`}
                >
                  <div className="text-xl mb-1">{opt.icon}</div>
                  <div className="text-sm font-medium text-text-primary">{opt.label}</div>
                  <div className="text-[10px] text-text-secondary mt-0.5">{opt.desc}</div>
                </button>
              ))}
            </div>
          </div>

          {error && <p className="text-red-500 text-sm text-center">{error}</p>}

          <Button type="submit" className="w-full" loading={loading} size="lg">
            Calculate My Targets
          </Button>
        </form>
      )}

      {/* Step 3: Show Calculated Targets */}
      {step === 'targets' && targets && (
        <div className="space-y-6">
          <div className="bg-surface rounded-card shadow-card p-6 text-center">
            <p className="text-text-secondary text-sm mb-1">Daily Calorie Target</p>
            <p className="text-4xl font-bold text-emerald">{targets.daily_calorie_target}</p>
            <p className="text-text-tertiary text-xs mt-1">kcal/day</p>
          </div>

          <div className="bg-surface rounded-card shadow-card p-6 text-center">
            <p className="text-text-secondary text-sm mb-1">Daily Protein Target</p>
            <p className="text-4xl font-bold text-protein">{targets.daily_protein_target}</p>
            <p className="text-text-tertiary text-xs mt-1">grams/day</p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-surface rounded-card shadow-card p-4 text-center">
              <p className="text-text-secondary text-xs">BMR</p>
              <p className="text-lg font-bold text-text-primary">{targets.bmr}</p>
              <p className="text-text-tertiary text-[10px]">kcal/day</p>
            </div>
            <div className="bg-surface rounded-card shadow-card p-4 text-center">
              <p className="text-text-secondary text-xs">TDEE</p>
              <p className="text-lg font-bold text-text-primary">{targets.tdee}</p>
              <p className="text-text-tertiary text-[10px]">kcal/day</p>
            </div>
          </div>

          <p className="text-text-tertiary text-xs text-center">
            Calculated using the Mifflin-St Jeor equation based on your profile.
            You can adjust these in Settings anytime.
          </p>

          <Button className="w-full" size="lg" onClick={() => router.push('/')}>
            Start Tracking
          </Button>
        </div>
      )}
    </div>
  );
}
