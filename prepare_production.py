import os

BACKEND_DIR = os.getcwd()
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

# 1. สร้างไฟล์ Config กลางให้ Frontend
config_file = """
// ⚙️ ตั้งค่า Server URL ตรงนี้ที่เดียว
export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';
export const SOCKET_URL = process.env.NEXT_PUBLIC_SOCKET_URL || 'http://localhost:5000';
"""

# 2. รายการไฟล์ที่จะแก้ให้ใช้ Config ใหม่
files_updates = {
    "src/utils/config.ts": config_file,

    # แก้ไฟล์ API Service
    "src/services/api.ts": """
import { API_URL } from '@/utils/config';

export const getShopBySlug = async (slug: string) => {
  try {
    const res = await fetch(`${API_URL}/api/shop/${slug}`);
    if (!res.ok) throw new Error('Failed to fetch shop data');
    return await res.json();
  } catch (error) {
    console.error("API Error:", error);
    return null;
  }
};
""",

    # แก้หน้า Dashboard (ใช้ API_URL + SOCKET_URL)
    "src/app/shop/dashboard/page.tsx": """
'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { io } from 'socket.io-client';
import { API_URL, SOCKET_URL } from '@/utils/config';

export default function ShopDashboard() {
  const router = useRouter();
  const [requests, setRequests] = useState<any[]>([]);
  const [shopSlug, setShopSlug] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('shopToken');
    const slug = localStorage.getItem('shopSlug');
    if (!token || !slug) { router.push('/shop/login'); return; }
    setShopSlug(slug);
    fetchRequests(slug);

    const socket = io(SOCKET_URL);
    socket.emit('join_shop', slug);
    socket.on('new_request', (newReq) => { setRequests(prev => [newReq, ...prev]); });
    return () => { socket.disconnect(); };
  }, []);

  const fetchRequests = async (slug: string) => {
    try {
        const res = await fetch(`${API_URL}/api/requests/${slug}`);
        const data = await res.json();
        if (data.success) { setRequests(data.data); setLoading(false); }
    } catch (err) { console.error(err); }
  };

  const handlePlay = async (id: string) => {
    await fetch(`${API_URL}/api/requests/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: 'played' })
    });
    setRequests(prev => prev.map(req => req._id === id ? {...req, status: 'played'} : req));
  };

  const handleLogout = () => { localStorage.clear(); router.push('/shop/login'); };

  if (loading) return <div className="p-10 text-center">Checking permission...</div>;

  return (
    <div className="min-h-screen bg-gray-100 font-sans text-gray-800 p-6">
      <nav className="bg-white shadow-sm p-4 rounded-xl mb-6 flex justify-between items-center">
        <div><h1 className="font-bold text-xl text-purple-700">UPZone Control</h1><p className="text-xs text-gray-400">Shop: {shopSlug}</p></div>
        <button onClick={handleLogout} className="text-sm text-red-500 border border-red-200 px-3 py-1 rounded hover:bg-red-50">Logout</button>
      </nav>
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="p-4 border-b border-gray-100 bg-gray-50 flex justify-between"><h2 className="font-bold text-lg">⏳ คิวรอขึ้นจอ</h2><span className="bg-purple-100 text-purple-600 px-2 py-1 rounded text-xs">{requests.length} รายการ</span></div>
        <table className="w-full text-left"><thead className="bg-gray-100 text-gray-500"><tr><th className="p-4">เวลา</th><th className="p-4">ประเภท</th><th className="p-4">รายละเอียด</th><th className="p-4 text-right">Action</th></tr></thead><tbody className="divide-y divide-gray-100">{requests.map((req) => (<tr key={req._id} className={req.status === 'played' ? 'bg-purple-50 opacity-50' : ''}><td className="p-4 text-xs text-gray-400">{new Date(req.createdAt).toLocaleTimeString('th-TH', {hour:'2-digit', minute:'2-digit'})}</td><td className="p-4"><span className={`px-2 py-1 rounded text-xs uppercase font-bold ${req.type === 'song' ? 'bg-purple-100 text-purple-700' : req.type === 'image' ? 'bg-pink-100 text-pink-700' : 'bg-blue-100 text-blue-700'}`}>{req.type}</span></td><td className="p-4"><div className="font-bold text-lg">{req.content.title || req.content.note}</div><div className="text-gray-500">{req.content.artist}</div>{req.slip_url && <a href={req.slip_url} target="_blank" className="text-xs text-green-600 underline">ดูสลิป</a>}</td><td className="p-4 text-right">{req.status !== 'played' && (<button onClick={() => handlePlay(req._id)} className="bg-purple-600 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-purple-700 transition">🚀 ขึ้นจอ</button>)}</td></tr>))}</tbody></table>
      </div>
    </div>
  );
}
""",

    # แก้หน้า Display
    "src/app/display/[slug]/page.tsx": """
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
""",

    # แก้หน้า Login
    "src/app/shop/login/page.tsx": """
'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { API_URL } from '@/utils/config';

export default function ShopLogin() {
  const router = useRouter();
  const [formData, setFormData] = useState({ slug: '', password: '' });
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
        const res = await fetch(`${API_URL}/api/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });
        const data = await res.json();
        if (data.success) {
            localStorage.setItem('shopToken', data.token);
            localStorage.setItem('shopSlug', data.shop_slug);
            alert("✅ เข้าสู่ระบบสำเร็จ!");
            router.push('/shop/dashboard');
        } else { alert("❌ " + data.message); }
    } catch (err) { alert("Login Error"); } finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center p-6">
      <div className="bg-white p-8 rounded-2xl shadow-2xl w-full max-w-sm">
        <h1 className="text-2xl font-bold mb-2 text-center text-slate-800">🏪 Shop Login</h1>
        <form onSubmit={handleLogin} className="space-y-4">
            <input required type="text" placeholder="ชื่อร้าน (Slug)" className="w-full border p-3 rounded-lg" onChange={(e) => setFormData({...formData, slug: e.target.value})} />
            <input required type="password" placeholder="รหัสผ่าน" className="w-full border p-3 rounded-lg" onChange={(e) => setFormData({...formData, password: e.target.value})} />
            <button disabled={loading} type="submit" className="w-full bg-purple-600 text-white py-3 rounded-xl font-bold">{loading ? '...' : 'เข้าสู่ระบบ'}</button>
        </form>
      </div>
    </div>
  );
}
"""
}

def prepare_production():
    print("🏭 Refactoring code for Production...")
    
    # Check folder
    if not os.path.exists(os.path.join(FRONTEND_DIR, "src/utils")):
        os.makedirs(os.path.join(FRONTEND_DIR, "src/utils"))

    for filename, content in files_updates.items():
        path = os.path.join(FRONTEND_DIR, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   ✅ Refactored: {filename}")

    print("\n✅ Code is now Clean & Scalable!")
    print("👉 Please RESTART 'npm run dev' on Frontend (Port 3000) to apply changes.")

if __name__ == "__main__":
    prepare_production()