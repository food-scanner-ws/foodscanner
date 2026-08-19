'use client';

import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';

export default function ScanPage() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const router = useRouter();
  
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [error, setError] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [useReference, setUseReference] = useState(true);
  const [capturedImage, setCapturedImage] = useState<string | null>(null);

  useEffect(() => {
    async function setupCamera() {
      try {
        const mediaStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment', width: { ideal: 1920 }, height: { ideal: 1080 } }
        });
        setStream(mediaStream);
        if (videoRef.current) {
          videoRef.current.srcObject = mediaStream;
        }
      } catch (err: any) {
        setError('Camera permission denied or unavailable. Please enable access in your settings.');
      }
    }
    setupCamera();

    return () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }
    };
  }, []);

  const handleCapture = async () => {
    if (!videoRef.current || !canvasRef.current) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    canvas.toBlob(async (blob) => {
      if (!blob) return;
      
      const imageUrl = URL.createObjectURL(blob);
      setCapturedImage(imageUrl);
      setAnalyzing(true);
      
      if (stream) {
        stream.getTracks().forEach(track => track.stop());
      }

      try {
        const result = await api.analyzeFood(blob, useReference);
        sessionStorage.setItem('scanResult', JSON.stringify(result));
        router.push('/results');
      } catch (err: any) {
        setError(err.message || 'Failed to analyze food image. Please try again.');
        setAnalyzing(false);
      }
    }, 'image/jpeg', 0.8);
  };

  return (
    <div className="relative w-full h-screen bg-black overflow-hidden flex flex-col max-w-app mx-auto">
      {/* Header Controls */}
      <div className="absolute top-0 w-full z-10 flex justify-between items-center p-4">
        <button 
          onClick={() => router.back()}
          className="text-white bg-black/30 p-2 rounded-full backdrop-blur"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
        <div className="text-white text-sm font-medium bg-black/30 px-3 py-1 rounded-full backdrop-blur">
          Place food inside the frame
        </div>
        <label className="flex items-center gap-2 text-white bg-black/30 px-3 py-1 rounded-full backdrop-blur text-sm">
          <input 
            type="checkbox" 
            checked={useReference} 
            onChange={(e) => setUseReference(e.target.checked)}
            className="accent-emerald-500"
          />
          Use Reference
        </label>
      </div>

      {error ? (
        <div className="flex-1 flex items-center justify-center p-6 text-center">
          <div className="bg-white/10 p-6 rounded-lg backdrop-blur">
            <p className="text-white mb-4">{error}</p>
            <button 
              onClick={() => router.back()}
              className="bg-emerald-600 text-white px-6 py-2 rounded-lg"
            >
              Go Back
            </button>
          </div>
        </div>
      ) : (
        <>
          {capturedImage ? (
            <div 
              className="absolute inset-0 bg-cover bg-center"
              style={{ backgroundImage: `url(${capturedImage})` }}
            />
          ) : (
            <video 
              ref={videoRef}
              autoPlay 
              playsInline 
              muted 
              className="absolute inset-0 w-full h-full object-cover"
            />
          )}

          {/* Framing Guide */}
          {!analyzing && (
            <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
              <div className="w-[80%] h-[50%] border-2 border-white/50 rounded-3xl" />
            </div>
          )}

          {/* Bottom Controls */}
          <div className="absolute bottom-0 w-full z-10 pb-12 pt-6 bg-gradient-to-t from-black/80 to-transparent flex justify-center">
            {analyzing ? (
              <div className="flex flex-col items-center">
                <div className="w-12 h-12 border-4 border-emerald-500 border-t-transparent rounded-full animate-spin mb-4" />
                <p className="text-white font-medium">Analyzing meal...</p>
              </div>
            ) : (
              <button 
                onClick={handleCapture}
                className="w-20 h-20 rounded-full bg-transparent border-4 border-emerald-500 flex items-center justify-center p-1"
              >
                <div className="w-full h-full bg-white rounded-full" />
              </button>
            )}
          </div>
        </>
      )}
      
      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
}
