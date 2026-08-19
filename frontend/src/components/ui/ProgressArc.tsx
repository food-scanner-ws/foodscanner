'use client'

interface ProgressArcProps {
  value: number
  max: number
  size?: number
  strokeWidth?: number
  color?: string
  label: string
  unit: string
  sublabel?: string
}

export function ProgressArc({ value, max, size = 160, strokeWidth = 10, color = '#0D7C5F', label, unit, sublabel }: ProgressArcProps) {
  const radius = (size - strokeWidth) / 2
  const circumference = 2 * Math.PI * radius
  const percentage = Math.min(value / max, 1)
  const dashOffset = circumference * (1 - percentage)
  const remaining = Math.max(max - value, 0)

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="#F0F0EC"
            strokeWidth={strokeWidth}
          />
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={dashOffset}
            strokeLinecap="round"
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-bold text-text-primary">{Math.round(remaining)}</span>
          <span className="text-xs text-text-secondary">{label}</span>
        </div>
      </div>
      {sublabel && (
        <p className="mt-2 text-sm text-text-secondary">
          {Math.round(value).toLocaleString()} / {max.toLocaleString()} {unit}
        </p>
      )}
    </div>
  )
}
