import os

FRONTEND_DIR = os.path.join(os.getcwd(), "client")

files_updates = {
    # 1. สร้างหน้าฟอร์มส่งข้อความ (Message Page)
    "src/app/r/[slug]/message/page.tsx": """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function MessageRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    setLoading(true);

    try {
        // ส่งข้อความ (ราคา 0 บาท หรือตามตั้งค่า)
        const res = await fetch('http://localhost:5000/api/requests', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                shop_slug: params.slug,
                type: 'message',
                price: 0, // ปกติข้อความมักจะฟรี หรือตั้งราคาถูกๆ
                content: {
                    note: message
                }
            })
        });

        if (res.ok) {
            alert("✅ ส่งข้อความสำเร็จ!");
            router.push(`/r/${params.slug}`);
        }
    } catch (err) {
        alert("Error sending message");
    } finally {
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-cyan-400">
            💬 ส่งข้อความขึ้นจอ
        </h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            <div className="bg-slate-800 p-4 rounded-xl border border-slate-700">
                <label className="block text-sm text-gray-400 mb-2">ข้อความของคุณ (Shoutout)</label>
                <textarea 
                    rows={4}
                    maxLength={100}
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    placeholder="เช่น โต๊ะ 4 โสดมากจ้า, HBD น้องพลอย..." 
                    className="w-full bg-slate-900 border border-slate-600 p-4 rounded-lg focus:outline-none focus:border-cyan-500 text-lg transition resize-none" 
                />
                <div className="text-right text-xs text-gray-500 mt-2">
                    {message.length}/100
                </div>
            </div>

            <button disabled={loading} type="submit" className="w-full bg-gradient-to-r from-blue-600 to-cyan-600 p-4 rounded-xl font-bold text-lg hover:opacity-90 transition disabled:opacity-50 shadow-lg shadow-blue-900/50">
                {loading ? 'กำลังส่ง...' : '🚀 ส่งข้อความ (ฟรี)'}
            </button>
            
            <button type="button" onClick={() => router.back()} className="w-full p-4 text-slate-400 hover:text-white">
                ยกเลิก
            </button>
        </form>
      </div>
    </div>
  );
}
""",

    # 2. แก้หน้า Display ให้รองรับ Type: Message (แสดงแบบตัววิ่ง/ตัวใหญ่)
    "src/app/display/[slug]/page.tsx": """
'use client';
import { useParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { io } from 'socket.io-client';

const SOCKET_URL = 'http://localhost:5000';

export default function DisplayPage() {
  const params = useParams();
  const [current, setCurrent] = useState<any>(null);

  useEffect(() => {
    const socket = io(SOCKET_URL);
    if (params.slug) socket.emit('join_shop', params.slug);

    socket.on('play_now', (data) => {
        console.log("New Content:", data);
        setCurrent(data);
        // ถ้าเป็นข้อความ ให้โชว์แค่ 15 วิพอ
        if (data.type === 'message') {
            setTimeout(() => setCurrent(null), 15000);
        }
    });

    return () => { socket.disconnect(); };
  }, [params.slug]);

  return (
    <div className="min-h-screen bg-green-500 overflow-hidden relative font-sans flex items-center justify-center">
      
      {/* Live Badge */}
      <div className="absolute top-4 right-4 bg-black/50 text-white px-4 py-2 rounded-full text-sm z-50 backdrop-blur-sm">
        🔴 Live Display: {params.slug}
      </div>

      {!current ? (
          <div className="text-white/50 font-bold text-3xl animate-pulse tracking-widest">
             UPZONE READY
          </div>
      ) : (
          <div className="w-full h-full flex items-center justify-center p-10 relative">
            
            {/* 🎵 SONG MODE */}
            {current.type === 'song' && (
                <div className="bg-black/90 text-white p-12 rounded-[3rem] border-l-[16px] border-purple-500 shadow-2xl w-full max-w-5xl flex items-center gap-10 animate-slide-up">
                    <div className="w-40 h-40 bg-purple-600 rounded-full flex items-center justify-center text-7xl animate-spin-slow shadow-[0_0_50px_rgba(147,51,234,0.5)]">
                        🎵
                    </div>
                    <div>
                        <p className="text-purple-300 text-xl uppercase tracking-wider mb-2 font-bold">Now Playing</p>
                        <h1 className="text-7xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-purple-200 mb-4 leading-tight drop-shadow-lg">
                            {current.content.title}
                        </h1>
                        <p className="text-4xl text-gray-300 font-medium">{current.content.artist}</p>
                        {current.content.note && <div className="mt-6 bg-white/10 p-4 rounded-xl text-xl border-l-4 border-yellow-400">💬 "{current.content.note}"</div>}
                    </div>
                </div>
            )}

            {/* 📸 IMAGE MODE */}
            {current.type === 'image' && (
                <div className="relative animate-pop-in max-w-6xl w-full flex justify-center">
                    <div className="relative bg-black p-4 rounded-[2rem] shadow-2xl overflow-hidden inline-block">
                        <img 
                            src={current.content.image_url} 
                            alt="User Upload" 
                            className="max-h-[85vh] object-contain rounded-xl"
                        />
                        {current.content.note && (
                            <div className="absolute bottom-8 left-0 right-0 text-center">
                                <span className="bg-black/80 text-white text-3xl font-bold px-10 py-4 rounded-full backdrop-blur-md border border-white/20 shadow-xl">
                                    {current.content.note}
                                </span>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* 💬 MESSAGE MODE (Marquee Style) */}
            {current.type === 'message' && (
                <div className="w-full absolute left-0 right-0 bg-black/80 py-20 backdrop-blur-md border-y-8 border-cyan-500 shadow-2xl animate-fade-in">
                    <div className="overflow-hidden whitespace-nowrap">
                        <h1 className="text-[8rem] font-black text-cyan-400 inline-block animate-marquee drop-shadow-[0_0_30px_rgba(34,211,238,0.8)] px-20">
                            {current.content.note} &nbsp;&nbsp; • &nbsp;&nbsp; {current.content.note} &nbsp;&nbsp; • &nbsp;&nbsp; {current.content.note}
                        </h1>
                    </div>
                    <div className="text-center text-white/50 mt-4 text-xl uppercase tracking-[0.5em] font-bold">
                        Message from Customer
                    </div>
                </div>
            )}

          </div>
      )}

      <style jsx global>{`
        @keyframes slide-up {
          from { transform: translateY(100px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
        @keyframes pop-in {
          0% { transform: scale(0.8); opacity: 0; }
          80% { transform: scale(1.05); opacity: 1; }
          100% { transform: scale(1); opacity: 1; }
        }
        @keyframes marquee {
          0% { transform: translateX(100%); }
          100% { transform: translateX(-100%); }
        }
        .animate-slide-up { animation: slide-up 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
        .animate-pop-in { animation: pop-in 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
        .animate-marquee { animation: marquee 15s linear infinite; }
        .animate-spin-slow { animation: spin 8s linear infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}
""",

    # 3. แก้ Menu Link หน้าแรก (ปลดล็อกปุ่มส่งข้อความ)
    "src/app/r/[slug]/page.tsx": """
'use client';
import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { getShopBySlug } from '@/services/api';
import Link from 'next/link';

export default function ShopPage() {
  const params = useParams();
  const [shop, setShop] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (params.slug) {
      getShopBySlug(params.slug as string).then((data) => {
        if (data?.success) setShop(data.data);
        setLoading(false);
      });
    }
  }, [params.slug]);

  if (loading) return <div className="min-h-screen bg-black text-white flex items-center justify-center">Loading...</div>;
  if (!shop) return <div className="min-h-screen bg-black text-white flex items-center justify-center">Shop Not Found ❌</div>;

  return (
    <div className="min-h-screen bg-slate-950 text-white font-sans pb-10">
      {/* HEADER */}
      <div className="relative h-48 bg-gradient-to-r from-purple-900 to-indigo-900 overflow-hidden shadow-lg">
        <div className="absolute inset-0 bg-black/30"></div>
        <div className="absolute bottom-6 left-6">
            <h1 className="text-3xl font-bold drop-shadow-lg text-white">{shop.name}</h1>
            <p className="text-sm text-purple-200 bg-black/40 px-2 py-1 rounded-md inline-block mt-1">@{shop.slug}</p>
        </div>
      </div>

      {/* STATUS BAR */}
      <div className="bg-slate-900 p-4 flex justify-between items-center border-b border-slate-800 sticky top-0 z-10 shadow-md">
        <div className="flex items-center gap-2">
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
            </span>
            <span className="text-xs text-green-400 font-bold uppercase tracking-wider">System Online</span>
        </div>
        <div className="text-xs text-slate-500">Queue: Idle</div>
      </div>

      {/* MENU GRID */}
      <div className="p-4 grid grid-cols-2 gap-4 mt-2">
        
        {/* 1. ขอเพลง */}
        <Link href={`/r/${params.slug}/song`} className="col-span-2 group">
            <div className="bg-slate-800 group-hover:bg-slate-700 group-active:scale-95 transition-all p-6 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer relative overflow-hidden shadow-lg">
                <div className="absolute top-0 right-0 bg-purple-600 text-xs px-2 py-1 rounded-bl-xl text-white font-bold">Popular</div>
                <span className="text-5xl mb-3 drop-shadow-md group-hover:scale-110 transition-transform">🎵</span>
                <span className="font-bold text-xl text-white">ขอเพลง</span>
                <span className="text-xs text-slate-400 mt-1 bg-slate-900/50 px-3 py-1 rounded-full">{shop.pricing?.song || 20} THB / Song</span>
            </div>
        </Link>

        {/* 2. ส่งข้อความ (UNLOCKED!) */}
        <Link href={`/r/${params.slug}/message`} className="col-span-1 group">
            <div className="bg-slate-800 hover:bg-slate-700 active:scale-95 transition-all p-5 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer h-full relative overflow-hidden">
                <span className="text-4xl mb-2 grayscale-0 group-hover:scale-110 transition-transform">💬</span>
                <span className="font-bold text-blue-200">ส่งข้อความ</span>
                <span className="text-xs text-slate-500 mt-1">Free</span>
            </div>
        </Link>

        {/* 3. ขึ้นรูปจอ */}
        <Link href={`/r/${params.slug}/image`} className="col-span-1 group">
            <div className="bg-slate-800 group-hover:bg-slate-700 group-active:scale-95 transition-all p-5 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer h-full shadow-lg">
                <span className="text-4xl mb-2 group-hover:rotate-12 transition-transform">📸</span>
                <span className="font-bold text-pink-200">ขึ้นรูปจอ</span>
                <span className="text-xs text-slate-400 mt-1 bg-slate-900/50 px-3 py-1 rounded-full">{shop.pricing?.image || 50} THB</span>
            </div>
        </Link>
      </div>

      <div className="mt-12 text-center text-slate-700 text-xs pb-10">
        <p>Powered by UPZone Platform</p>
        <p className="mt-1 opacity-50">ID: {shop._id}</p>
      </div>
    </div>
  );
}
"""
}

def enable_messages():
    print("💬 Unlocking Message Feature & Upgrading Display...")
    
    for filename, content in files_updates.items():
        path = os.path.join(FRONTEND_DIR, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   🟠 Updated: {filename}")

    print("\n✅ Message Feature Ready!")
    print("⚠️  ACTION REQUIRED: Restart Frontend (Port 3000) only.")

if __name__ == "__main__":
    enable_messages()