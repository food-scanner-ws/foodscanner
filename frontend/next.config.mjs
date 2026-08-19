/** @type {import('next').NextConfig} */
const nextConfig = {
  // Vercel needs the default output; 'standalone' is only for the Docker runner
  // (frontend/Dockerfile copies .next/standalone). VERCEL=1 is set by Vercel builds.
  output: process.env.VERCEL ? undefined : 'standalone',
  images: {
    remotePatterns: [
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '8000',
      },
      {
        protocol: 'http',
        hostname: 'backend',
        port: '8000',
      },
    ],
  },
}

export default nextConfig
