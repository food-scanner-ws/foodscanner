'use client'

import { ReactNode, useEffect } from 'react'
import { cn } from '@/lib/utils'

interface BottomSheetProps {
  open: boolean
  onClose: () => void
  title?: string
  children: ReactNode
}

export function BottomSheet({ open, onClose, title, children }: BottomSheetProps) {
  useEffect(() => {
    if (open) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => { document.body.style.overflow = '' }
  }, [open])

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50">
      <div className="absolute inset-0 bg-black/40 animate-fade-in" onClick={onClose} />
      <div className="absolute bottom-0 left-0 right-0 bg-surface rounded-t-2xl shadow-sheet animate-slide-up max-h-[85vh] overflow-y-auto safe-bottom">
        <div className="sticky top-0 bg-surface pt-3 pb-2 px-5 rounded-t-2xl">
          <div className="w-10 h-1 bg-border rounded-full mx-auto mb-4" />
          {title && <h2 className="text-lg font-semibold text-text-primary">{title}</h2>}
        </div>
        <div className="px-5 pb-6">
          {children}
        </div>
      </div>
    </div>
  )
}
