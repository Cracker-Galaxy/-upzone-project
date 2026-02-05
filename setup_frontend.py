import os

# กำหนด path ไปยัง folder client ที่เพิ่งสร้าง
BASE_DIR = os.path.join(os.getcwd(), "client")

# โครงสร้างไฟล์ Frontend
frontend_files = {
    "src/services": {
        "api.ts": """
const API_URL = 'http://localhost:5000/api';

export const getShopBySlug = async (slug: string) => {
  try {
    const res = await fetch(`${API_URL}/shop/${slug}`);
    if (!res.ok) throw new Error('Failed to fetch shop data');
    return await res.json();
  } catch (error) {
    console.error("API Error:", error);
    return null;
  }
};
"""
    },
    "src/app/r/[slug]": {
        "page.tsx": """
'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { getShopBySlug } from '@/services/api';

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
    <div className="min-h-screen bg-slate-950 text-white font-sans">
      {/* --- HEADER --- */}
      <div className="relative h-48 bg-gradient-to-r from-purple-900 to-indigo-900 overflow-hidden">
        <div className="absolute inset-0 bg-black/30"></div>
        <div className="absolute bottom-4 left-4">
            <h1 className="text-3xl font-bold drop-shadow-lg">{shop.name}</h1>
            <p className="text-sm text-gray-300">@{shop.slug}</p>
        </div>
      </div>

      {/* --- STATUS BAR --- */}
      <div className="bg-slate-900 p-3 flex justify-between items-center border-b border-slate-800">
        <div className="flex items-center gap-2">
            <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
            <span className="text-xs text-green-400">System Online</span>
        </div>
        <div className="text-xs text-slate-400">Queue: Idle</div>
      </div>

      {/* --- MENU GRID --- */}
      <div className="p-4 grid grid-cols-2 gap-4 mt-2">
        {/* Card: Request Song */}
        <button className="col-span-2 bg-slate-800 hover:bg-slate-700 p-6 rounded-2xl border border-slate-700 flex flex-col items-center transition-all active:scale-95">
            <span className="text-4xl mb-2">🎵</span>
            <span className="font-bold text-lg">ขอเพลง</span>
            <span className="text-xs text-slate-400 mt-1">{shop.pricing?.song || 20} THB / Song</span>
        </button>

        {/* Card: Send Message */}
        <button className="bg-slate-800 hover:bg-slate-700 p-5 rounded-2xl border border-slate-700 flex flex-col items-center transition-all active:scale-95">
            <span className="text-3xl mb-2">💬</span>
            <span className="font-bold">ส่งข้อความ</span>
            <span className="text-xs text-slate-400 mt-1">Free</span>
        </button>

        {/* Card: Send Image */}
        <button className="bg-slate-800 hover:bg-slate-700 p-5 rounded-2xl border border-slate-700 flex flex-col items-center transition-all active:scale-95">
            <span className="text-3xl mb-2">📸</span>
            <span className="font-bold">ขึ้นรูปจอ</span>
            <span className="text-xs text-slate-400 mt-1">{shop.pricing?.image || 50} THB</span>
        </button>
      </div>

      {/* --- FOOTER --- */}
      <div className="mt-8 text-center text-slate-600 text-xs pb-8">
        Powered by UPZone Platform
      </div>
    </div>
  );
}
"""
    },
    "src/app": {
        "page.tsx": """
import Link from 'next/link';

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-black text-white p-4 text-center">
      <h1 className="text-5xl font-bold bg-gradient-to-r from-blue-500 to-purple-500 text-transparent bg-clip-text mb-4">
        UPZone
      </h1>
      <p className="text-gray-400 mb-8">The Ultimate Interactive Display Platform</p>
      
      <Link 
        href="/r/space-bar"
        className="px-6 py-3 bg-white text-black rounded-full font-bold hover:bg-gray-200 transition"
      >
        🚀 Try Demo Shop (Space Bar)
      </Link>
    </div>
  );
}
"""
    }
}

def create_frontend():
    print("🎨 Setting up Frontend Pages...")
    
    for folder_path, files in frontend_files.items():
        # สร้าง Path เต็ม
        full_folder_path = os.path.join(BASE_DIR, folder_path)
        
        # สร้าง Folder
        os.makedirs(full_folder_path, exist_ok=True)
        print(f"📁 Verified: {folder_path}")
        
        # สร้างไฟล์
        for filename, content in files.items():
            file_path = os.path.join(full_folder_path, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   📄 Created: {filename}")

    print("\n✅ Frontend Pages Generated Successfully!")
    print("   👉 Next step: Run 'npm run dev' inside 'client' folder.")

if __name__ == "__main__":
    create_frontend()