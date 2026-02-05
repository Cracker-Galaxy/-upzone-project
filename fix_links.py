import os

FRONTEND_DIR = os.path.join(os.getcwd(), "client")

# เนื้อหาไฟล์ที่จะแก้ (เพิ่ม Link และ Click Action)
new_content = """
'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { getShopBySlug } from '@/services/api';
import Link from 'next/link'; // <--- Import Link

export default function ShopPage() {
  const params = useParams();
  const [shop, setShop] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (params.slug) {
      getShopBySlug(params.slug as string).then((data) => {
        if (data?.success) {
          setShop(data.data);
        }
        setLoading(false);
      });
    }
  }, [params.slug]);

  if (loading) return <div className="min-h-screen bg-black text-white flex items-center justify-center">Loading...</div>;
  if (!shop) return <div className="min-h-screen bg-black text-white flex items-center justify-center">Shop Not Found ❌</div>;

  return (
    <div className="min-h-screen bg-slate-950 text-white font-sans pb-10">
      {/* --- HEADER --- */}
      <div className="relative h-48 bg-gradient-to-r from-purple-900 to-indigo-900 overflow-hidden shadow-lg">
        <div className="absolute inset-0 bg-black/30"></div>
        <div className="absolute bottom-6 left-6">
            <h1 className="text-3xl font-bold drop-shadow-lg text-white">{shop.name}</h1>
            <p className="text-sm text-purple-200 bg-black/40 px-2 py-1 rounded-md inline-block mt-1">@{shop.slug}</p>
        </div>
      </div>

      {/* --- STATUS BAR --- */}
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

      {/* --- MENU GRID --- */}
      <div className="p-4 grid grid-cols-2 gap-4 mt-2">
        
        {/* 1. ปุ่มขอเพลง (Link ไปหน้า /song) */}
        <Link href={`/r/${params.slug}/song`} className="col-span-2 group">
            <div className="bg-slate-800 group-hover:bg-slate-700 group-active:scale-95 transition-all p-6 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer relative overflow-hidden shadow-lg">
                <div className="absolute top-0 right-0 bg-purple-600 text-xs px-2 py-1 rounded-bl-xl text-white font-bold">Popular</div>
                <span className="text-5xl mb-3 drop-shadow-md group-hover:scale-110 transition-transform">🎵</span>
                <span className="font-bold text-xl text-white">ขอเพลง</span>
                <span className="text-xs text-slate-400 mt-1 bg-slate-900/50 px-3 py-1 rounded-full">{shop.pricing?.song || 20} THB / Song</span>
            </div>
        </Link>

        {/* 2. ปุ่มส่งข้อความ (Alert ไว้ก่อน เพราะยังไม่ได้ทำหน้าแยก) */}
        <button onClick={() => alert("🔜 ฟีเจอร์นี้กำลังมา! ใช้เมนู 'ขอเพลง' พิมพ์ข้อความแทนได้ครับ")} className="col-span-1 bg-slate-800 hover:bg-slate-700 active:scale-95 transition-all p-5 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer opacity-80 hover:opacity-100">
            <span className="text-4xl mb-2 grayscale">💬</span>
            <span className="font-bold text-gray-400">ส่งข้อความ</span>
            <span className="text-xs text-slate-500 mt-1">Coming Soon</span>
        </button>

        {/* 3. ปุ่มขึ้นรูปจอ (Link ไปหน้า /image) */}
        <Link href={`/r/${params.slug}/image`} className="col-span-1 group">
            <div className="bg-slate-800 group-hover:bg-slate-700 group-active:scale-95 transition-all p-5 rounded-2xl border border-slate-700 flex flex-col items-center cursor-pointer h-full shadow-lg">
                <span className="text-4xl mb-2 group-hover:rotate-12 transition-transform">📸</span>
                <span className="font-bold text-white">ขึ้นรูปจอ</span>
                <span className="text-xs text-slate-400 mt-1 bg-slate-900/50 px-3 py-1 rounded-full">{shop.pricing?.image || 50} THB</span>
            </div>
        </Link>
      </div>

      {/* --- FOOTER --- */}
      <div className="mt-12 text-center text-slate-700 text-xs pb-10">
        <p>Powered by UPZone Platform</p>
        <p className="mt-1 opacity-50">ID: {shop._id}</p>
      </div>
    </div>
  );
}
"""

def apply_fix():
    target_file = os.path.join(FRONTEND_DIR, "src/app/r/[slug]/page.tsx")
    
    print(f"🔧 Fixing links in: {target_file}")
    
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(new_content.strip())
        
    print("✅ Menu Links Updated! Pages should be clickable now.")

if __name__ == "__main__":
    apply_fix()