'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import Link from 'next/link';

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(email, password);
      router.push('/');
    } catch (err: any) {
      setError(err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-app mx-auto min-h-screen flex flex-col justify-center px-6 bg-[#FAFAF7]">
      <div className="text-center mb-10">
        <h1 className="text-4xl font-bold text-[#0D7C5F] mb-2">FoodScanner</h1>
        <p className="text-gray-500">Track your nutrition</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <Input
          label="Email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <Input
          label="Password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        
        {error && <p className="text-red-500 text-sm text-center">{error}</p>}
        
        <Button
          type="submit"
          className="w-full bg-[#0D7C5F] hover:bg-emerald-800 text-white"
          loading={loading}
          size="lg"
        >
          Login
        </Button>
      </form>

      <div className="mt-8 text-center text-sm">
        <Link href="/register" className="text-[#0D7C5F] font-medium hover:underline">
          Don't have an account? Register
        </Link>
      </div>
    </div>
  );
}
