'use client';
import { useParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { io } from 'socket.io-client';
import { SOCKET_URL } from '@/utils/config';

export default function DisplayPage() {
  const params = useParams();
  const [current, setCurrent] = useState<any>(null);

  useEffect(() => {
    const socket = io(SOCKET_URL);
    if (params.slug) socket.emit('join_shop', params.slug);
    socket.on('play_now', (data) => {
        setCurrent(data);
        if (data.type === 'message') setTimeout(() => setCurrent(null), 15000);
    });
    return () => { socket.disconnect(); };
  }, [params.slug]);

  return (
    <div className="min-h-screen bg-green-500 overflow-hidden relative font-sans flex items-center justify-center">
      <div className="absolute top-4 right-4 bg-black/50 text-white px-4 py-2 rounded-full text-sm z-50 backdrop-blur-sm">🔴 Live: {params.slug}</div>
      {!current ? (<div className="text-white/50 font-bold text-3xl animate-pulse tracking-widest">UPZONE READY</div>) : (
          <div className="w-full h-full flex items-center justify-center p-10 relative">
            {current.type === 'song' && (<div className="bg-black/90 text-white p-12 rounded-[3rem] border-l-[16px] border-purple-500 shadow-2xl w-full max-w-5xl flex items-center gap-10 animate-slide-up"><div className="w-40 h-40 bg-purple-600 rounded-full flex items-center justify-center text-7xl animate-spin-slow">🎵</div><div><p className="text-purple-300 text-xl uppercase tracking-wider mb-2 font-bold">Now Playing</p><h1 className="text-7xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-purple-200 mb-4 leading-tight">{current.content.title}</h1><p className="text-4xl text-gray-300 font-medium">{current.content.artist}</p>{current.content.note && <div className="mt-6 bg-white/10 p-4 rounded-xl text-xl border-l-4 border-yellow-400">💬 "{current.content.note}"</div>}</div></div>)}
            {current.type === 'image' && (<div className="relative animate-pop-in max-w-6xl w-full flex justify-center"><div className="relative bg-black p-4 rounded-[2rem] shadow-2xl overflow-hidden inline-block"><img src={current.content.image_url} alt="User Upload" className="max-h-[85vh] object-contain rounded-xl"/>{current.content.note && (<div className="absolute bottom-8 left-0 right-0 text-center"><span className="bg-black/80 text-white text-3xl font-bold px-10 py-4 rounded-full backdrop-blur-md border border-white/20 shadow-xl">{current.content.note}</span></div>)}</div></div>)}
            {current.type === 'message' && (<div className="w-full absolute left-0 right-0 bg-black/80 py-20 backdrop-blur-md border-y-8 border-cyan-500 shadow-2xl animate-fade-in"><div className="overflow-hidden whitespace-nowrap"><h1 className="text-[8rem] font-black text-cyan-400 inline-block animate-marquee px-20">{current.content.note} &nbsp; • &nbsp; {current.content.note}</h1></div></div>)}
          </div>
      )}
      <style jsx global>{`
        @keyframes slide-up { from { transform: translateY(100px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
        @keyframes pop-in { 0% { transform: scale(0.8); opacity: 0; } 80% { transform: scale(1.05); opacity: 1; } 100% { transform: scale(1); opacity: 1; } }
        @keyframes marquee { 0% { transform: translateX(100%); } 100% { transform: translateX(-100%); } }
        .animate-slide-up { animation: slide-up 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
        .animate-pop-in { animation: pop-in 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
        .animate-marquee { animation: marquee 15s linear infinite; }
        .animate-spin-slow { animation: spin 8s linear infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}