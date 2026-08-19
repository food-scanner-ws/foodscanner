'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { useAuth } from '@/lib/auth';
import type { WeeklySummary } from '@/types';

type Projection = { week: number; projected_kg: number; target_kg: number };
type ProjectionData = {
  projections: Projection[];
  current_weight_kg: number;
  avg_daily_calories: number;
  tdee: number;
  days_tracked: number;
};

export default function AnalyticsPage() {
  const { user } = useAuth();
  const [weekly, setWeekly] = useState<WeeklySummary | null>(null);
  const [projection, setProjection] = useState<ProjectionData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    const fetchData = async () => {
      try {
        const [w, p] = await Promise.all([
          api.getWeeklyNutrition().catch(() => null),
          api.getWeightProjection().catch(() => null),
        ]);
        setWeekly(w);
        setProjection(p);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [user]);

  if (!user) return null;

  if (loading) {
    return (
      <div className="max-w-app mx-auto px-4 pt-6 pb-24">
        <h1 className="text-2xl font-bold text-text-primary mb-6">Analytics</h1>
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-surface rounded-card shadow-card p-6 h-48 animate-skeleton" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-app mx-auto px-4 pt-6 pb-24">
      <h1 className="text-2xl font-bold text-text-primary mb-6">Analytics</h1>

      {/* Weekly Summary Stats */}
      {weekly && (
        <div className="grid grid-cols-2 gap-3 mb-6">
          <StatCard label="Avg Calories" value={Math.round(weekly.avg_calories)} unit="kcal" />
          <StatCard label="Avg Protein" value={Math.round(weekly.avg_protein)} unit="g" color="protein" />
          <StatCard label="Days Tracked" value={weekly.days_tracked} unit="/7" />
          <StatCard label="Meals Logged" value={weekly.meals_logged} unit="" />
        </div>
      )}

      {/* Weekly Calorie Bar Chart */}
      {weekly && weekly.daily_data.length > 0 && (
        <div className="bg-surface rounded-card shadow-card p-5 mb-6">
          <h2 className="text-sm font-semibold text-text-primary mb-4">This Week — Calories</h2>
          <BarChart
            data={weekly.daily_data.map((d) => ({
              label: new Date(d.date + 'T00:00:00').toLocaleDateString('en', { weekday: 'short' }),
              value: d.calories,
            }))}
            target={weekly.calorie_target}
            color="#0D7C5F"
          />
        </div>
      )}

      {/* Weekly Protein Bar Chart */}
      {weekly && weekly.daily_data.length > 0 && (
        <div className="bg-surface rounded-card shadow-card p-5 mb-6">
          <h2 className="text-sm font-semibold text-text-primary mb-4">This Week — Protein</h2>
          <BarChart
            data={weekly.daily_data.map((d) => ({
              label: new Date(d.date + 'T00:00:00').toLocaleDateString('en', { weekday: 'short' }),
              value: d.protein,
            }))}
            target={weekly.protein_target}
            color="#E07C3E"
          />
        </div>
      )}

      {/* Weight Projection */}
      {projection && projection.projections.length > 0 && projection.current_weight_kg > 0 && (
        <div className="bg-surface rounded-card shadow-card p-5 mb-6">
          <h2 className="text-sm font-semibold text-text-primary mb-1">12-Week Weight Projection</h2>
          <p className="text-xs text-text-tertiary mb-4">
            Based on {projection.days_tracked > 0 ? `${projection.days_tracked} days of tracking` : 'your targets'}
            {projection.avg_daily_calories > 0 && ` · avg ${projection.avg_daily_calories} kcal/day`}
            {projection.tdee > 0 && ` · TDEE ${projection.tdee} kcal`}
          </p>
          <WeightChart projections={projection.projections} />
          <div className="flex items-center justify-center gap-6 mt-3 text-xs">
            <div className="flex items-center gap-1.5">
              <div className="w-3 h-0.5 bg-emerald rounded" />
              <span className="text-text-secondary">Target</span>
            </div>
            {projection.days_tracked > 0 && (
              <div className="flex items-center gap-1.5">
                <div className="w-3 h-0.5 bg-protein rounded" />
                <span className="text-text-secondary">Projected</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Empty state */}
      {!weekly && !projection && (
        <div className="text-center py-16 text-text-secondary">
          <p className="text-lg mb-2">No data yet</p>
          <p className="text-sm">Start scanning meals to see your analytics</p>
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value, unit, color }: { label: string; value: number; unit: string; color?: string }) {
  return (
    <div className="bg-surface rounded-card shadow-card p-4">
      <p className="text-xs text-text-secondary mb-1">{label}</p>
      <p className={`text-2xl font-bold ${color === 'protein' ? 'text-protein' : 'text-text-primary'}`}>
        {value}
        <span className="text-sm font-normal text-text-tertiary ml-1">{unit}</span>
      </p>
    </div>
  );
}

function BarChart({ data, target, color }: { data: { label: string; value: number }[]; target: number; color: string }) {
  const maxVal = Math.max(...data.map((d) => d.value), target) || 1;
  const chartHeight = 140;

  return (
    <div className="relative">
      {/* Target line */}
      <div
        className="absolute left-0 right-0 border-t border-dashed border-gray-300"
        style={{ bottom: `${(target / maxVal) * chartHeight}px` }}
      >
        <span className="absolute -top-3 right-0 text-[10px] text-text-tertiary">{target}</span>
      </div>

      <div className="flex items-end justify-between gap-1" style={{ height: `${chartHeight}px` }}>
        {data.map((d, i) => {
          const height = maxVal > 0 ? (d.value / maxVal) * chartHeight : 0;
          const overTarget = d.value > target;
          return (
            <div key={i} className="flex-1 flex flex-col items-center">
              <span className="text-[10px] text-text-tertiary mb-1">
                {d.value > 0 ? d.value : ''}
              </span>
              <div
                className="w-full rounded-t-sm transition-all"
                style={{
                  height: `${Math.max(height, 2)}px`,
                  backgroundColor: d.value === 0 ? '#E5E7EB' : overTarget ? '#EF4444' : color,
                  opacity: d.value === 0 ? 0.3 : 0.85,
                }}
              />
            </div>
          );
        })}
      </div>
      <div className="flex justify-between mt-2">
        {data.map((d, i) => (
          <div key={i} className="flex-1 text-center text-[10px] text-text-secondary">
            {d.label}
          </div>
        ))}
      </div>
    </div>
  );
}

function WeightChart({ projections }: { projections: Projection[] }) {
  if (projections.length === 0) return null;

  const allWeights = projections.flatMap((p) => [p.projected_kg, p.target_kg]);
  const minW = Math.min(...allWeights) - 1;
  const maxW = Math.max(...allWeights) + 1;
  const range = maxW - minW || 1;

  const width = 320;
  const height = 160;
  const padX = 30;
  const padY = 20;
  const chartW = width - padX * 2;
  const chartH = height - padY * 2;

  const toX = (week: number) => padX + (week / 12) * chartW;
  const toY = (kg: number) => padY + chartH - ((kg - minW) / range) * chartH;

  const targetPath = projections.map((p, i) => `${i === 0 ? 'M' : 'L'} ${toX(p.week)} ${toY(p.target_kg)}`).join(' ');
  const projectedPath = projections.map((p, i) => `${i === 0 ? 'M' : 'L'} ${toX(p.week)} ${toY(p.projected_kg)}`).join(' ');

  // Y-axis labels
  const ySteps = 5;
  const yLabels = Array.from({ length: ySteps + 1 }, (_, i) => minW + (range / ySteps) * i);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="w-full" preserveAspectRatio="xMidYMid meet">
      {/* Grid lines */}
      {yLabels.map((kg, i) => (
        <g key={i}>
          <line x1={padX} y1={toY(kg)} x2={width - padX} y2={toY(kg)} stroke="#F0F0EC" strokeWidth="0.5" />
          <text x={padX - 4} y={toY(kg) + 3} textAnchor="end" className="fill-text-tertiary" fontSize="8">
            {Math.round(kg)}
          </text>
        </g>
      ))}

      {/* X-axis labels */}
      {[0, 4, 8, 12].map((w) => (
        <text key={w} x={toX(w)} y={height - 4} textAnchor="middle" className="fill-text-tertiary" fontSize="8">
          W{w}
        </text>
      ))}

      {/* Target line */}
      <path d={targetPath} fill="none" stroke="#0D7C5F" strokeWidth="2" strokeDasharray="6 3" />

      {/* Projected line */}
      <path d={projectedPath} fill="none" stroke="#E07C3E" strokeWidth="2" />

      {/* End points */}
      {projections.length > 0 && (
        <>
          <circle cx={toX(12)} cy={toY(projections[12]?.target_kg ?? 0)} r="3" fill="#0D7C5F" />
          <circle cx={toX(12)} cy={toY(projections[12]?.projected_kg ?? 0)} r="3" fill="#E07C3E" />

          {/* End labels */}
          <text x={toX(12) + 4} y={toY(projections[12]?.target_kg ?? 0) + 3} fontSize="8" className="fill-emerald font-medium">
            {projections[12]?.target_kg} kg
          </text>
          <text x={toX(12) + 4} y={toY(projections[12]?.projected_kg ?? 0) + 3} fontSize="8" className="fill-protein font-medium">
            {projections[12]?.projected_kg} kg
          </text>
        </>
      )}

      {/* Start point */}
      <circle cx={toX(0)} cy={toY(projections[0].projected_kg)} r="3" fill="#1A1A1A" />
    </svg>
  );
}
