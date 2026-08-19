import { cn } from '@/lib/utils'

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('animate-skeleton bg-border rounded-card', className)} />
}

export function MealCardSkeleton() {
  return (
    <div className="space-y-3 py-4">
      <Skeleton className="h-4 w-24" />
      <div className="space-y-2">
        <div className="flex justify-between">
          <Skeleton className="h-4 w-32" />
          <Skeleton className="h-4 w-20" />
        </div>
        <div className="flex justify-between">
          <Skeleton className="h-4 w-28" />
          <Skeleton className="h-4 w-20" />
        </div>
      </div>
    </div>
  )
}

export function DashboardSkeleton() {
  return (
    <div className="space-y-8 px-5 pt-6">
      <Skeleton className="h-4 w-40 mx-auto" />
      <div className="flex justify-center gap-8">
        <Skeleton className="h-40 w-40 rounded-full" />
        <Skeleton className="h-40 w-40 rounded-full" />
      </div>
      <Skeleton className="h-14 w-full rounded-xl" />
      <div className="space-y-4">
        <MealCardSkeleton />
        <MealCardSkeleton />
        <MealCardSkeleton />
      </div>
    </div>
  )
}
