import type { Metadata, Viewport } from 'next'
import { GeistSans } from 'geist/font/sans'
import { AuthProvider } from '@/lib/auth'
import { BottomNav } from '@/components/layout/BottomNav'
import { ToastProvider } from '@/components/ui/Toast'
import './globals.css'

export const metadata: Metadata = {
  title: 'FoodScanner',
  description: 'Track your nutrition with AI-powered food recognition',
  manifest: '/manifest.json',
}

export const viewport: Viewport = {
  themeColor: '#0D7C5F',
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
  userScalable: false,
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={GeistSans.variable}>
      <body className="font-sans bg-background min-h-screen">
        <AuthProvider>
          <ToastProvider>
            <main>{children}</main>
            <BottomNav />
          </ToastProvider>
        </AuthProvider>
      </body>
    </html>
  )
}
