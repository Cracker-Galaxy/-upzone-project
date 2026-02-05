import os

BASE_DIR = os.path.join(os.getcwd(), "client")

new_pages = {
    # ----------------------------------------------------
    # 1. หน้า DISPLAY (สำหรับขึ้นจอ LED / OBS)
    # ----------------------------------------------------
    "src/app/display/[slug]": {
        "page.tsx": """
'use client';
import { useParams } from 'next/navigation';

export default function DisplayPage() {
  const params = useParams();

  return (
    <div className="min-h-screen bg-green-500 overflow-hidden relative font-sans">
      {/* หมายเหตุ: Background สีเขียว (Green Screen) 
        เพื่อให้ร้านนำไปใช้ใน OBS แล้ว Key สีออกได้ง่าย 
        หรือจะเปลี่ยนเป็น bg-transparent ถ้าใช้ overlay browser 
      */}
      
      <div className="absolute top-4 right-4 bg-black/50 text-white px-4 py-2 rounded-full text-sm">
        🔴 Live Display: {params.slug}
      </div>

      {/* --- MOCKUP OVERLAY AREA --- */}
      <div className="absolute bottom-10 left-10 right-10 flex gap-4 items-end">
        
        {/* กล่องแสดงเพลงที่กำลังเล่น */}
        <div className="bg-black/80 text-white p-6 rounded-3xl border-l-8 border-purple-500 shadow-2xl animate-bounce-slow w-2/3">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 bg-purple-600 rounded-full flex items-center justify-center text-3xl">
                🎵
            </div>
            <div>
                <p className="text-gray-300 text-sm uppercase tracking-wider">Now Playing</p>
                <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
                    ทรงอย่างแบด (Bad Boy)
                </h1>
                <p className="text-xl">Paper Planes</p>
            </div>
          </div>
        </div>

        {/* กล่องแสดงรูปทางขวา */}
        <div className="w-1/3 bg-black/80 p-2 rounded-3xl border border-gray-700">
            <div className="aspect-video bg-gray-800 rounded-xl flex items-center justify-center text-gray-500">
                (Waiting for Image...)
            </div>
        </div>

      </div>
    </div>
  );
}
"""
    },

    # ----------------------------------------------------
    # 2. หน้า REQUEST SONG (ฟอร์มขอเพลง)
    # ----------------------------------------------------
    "src/app/r/[slug]/song": {
        "page.tsx": """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function SongRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    // Simulation API Call
    setTimeout(() => {
        alert("ส่งคำขอแล้ว! (Mockup)");
        setLoading(false);
        router.push(`/r/${params.slug}`); // กลับหน้าหลัก
    }, 1500);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center">🎵 ขอเพลง</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label className="block text-sm text-gray-400 mb-1">ชื่อเพลง</label>
                <input required type="text" placeholder="เช่น ทรงอย่างแบด" className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" />
            </div>
            <div>
                <label className="block text-sm text-gray-400 mb-1">ศิลปิน (ถ้าทราบ)</label>
                <input type="text" placeholder="เช่น Paper Planes" className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" />
            </div>
            <div>
                <label className="block text-sm text-gray-400 mb-1">ข้อความถึงดีเจ/นักร้อง</label>
                <input type="text" placeholder="ขอให้เพื่อนโต้งครับ" className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" />
            </div>

            <div className="pt-4">
                <button disabled={loading} type="submit" className="w-full bg-gradient-to-r from-purple-600 to-indigo-600 p-4 rounded-xl font-bold text-lg hover:opacity-90 transition disabled:opacity-50">
                    {loading ? 'กำลังส่ง...' : '💸 จ่ายเงิน 20 บาท & ส่ง'}
                </button>
                <button type="button" onClick={() => router.back()} className="w-full mt-3 p-4 rounded-xl text-slate-400 hover:text-white transition">
                    ยกเลิก
                </button>
            </div>
        </form>
      </div>
    </div>
  );
}
"""
    },

    # ----------------------------------------------------
    # 3. หน้า SHOP DASHBOARD (หลังบ้านร้านค้า)
    # ----------------------------------------------------
    "src/app/shop/dashboard": {
        "page.tsx": """
'use client';

export default function ShopDashboard() {
  return (
    <div className="min-h-screen bg-gray-100 font-sans text-gray-800">
      {/* Navbar */}
      <nav className="bg-white shadow-sm p-4 flex justify-between items-center">
        <h1 className="font-bold text-xl text-purple-700">UPZone Shop Panel</h1>
        <div className="flex gap-4 text-sm">
            <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full">● Online</span>
            <span className="font-bold">Space Bar & Bistro</span>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
        
        {/* Stat Cards */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h3 className="text-gray-500 text-sm">รายได้วันนี้</h3>
            <p className="text-3xl font-bold text-gray-900">฿ 1,250</p>
            <p className="text-green-500 text-sm mt-2">▲ +12% จากเมื่อวาน</p>
        </div>
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h3 className="text-gray-500 text-sm">คิวรออนุมัติ</h3>
            <p className="text-3xl font-bold text-orange-500">5</p>
            <p className="text-gray-400 text-sm mt-2">เพลง 3 / รูป 2</p>
        </div>
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h3 className="text-gray-500 text-sm">ขึ้นจอไปแล้ว</h3>
            <p className="text-3xl font-bold text-blue-500">142</p>
        </div>

        {/* Queue List */}
        <div className="md:col-span-2 bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex justify-between items-center">
                <h2 className="font-bold">⏳ รายการรอดำเนินการ (Incoming)</h2>
                <button className="text-sm text-purple-600 hover:underline">จัดการทั้งหมด</button>
            </div>
            <table className="w-full text-left text-sm">
                <thead className="bg-gray-50 text-gray-500">
                    <tr>
                        <th className="p-4">เวลา</th>
                        <th className="p-4">ประเภท</th>
                        <th className="p-4">รายละเอียด</th>
                        <th className="p-4">ยอดเงิน</th>
                        <th className="p-4">Action</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                    <tr>
                        <td className="p-4">20:45</td>
                        <td className="p-4"><span className="bg-purple-100 text-purple-700 px-2 py-1 rounded text-xs">เพลง</span></td>
                        <td className="p-4">ทรงอย่างแบด - Paper Planes</td>
                        <td className="p-4 font-bold">฿20</td>
                        <td className="p-4 flex gap-2">
                            <button className="bg-green-500 text-white px-3 py-1 rounded hover:bg-green-600">✔</button>
                            <button className="bg-red-500 text-white px-3 py-1 rounded hover:bg-red-600">✖</button>
                        </td>
                    </tr>
                    <tr>
                        <td className="p-4">20:46</td>
                        <td className="p-4"><span className="bg-blue-100 text-blue-700 px-2 py-1 rounded text-xs">รูปภาพ</span></td>
                        <td className="p-4">รูปโต๊ะ 4 (HBD.jpg)</td>
                        <td className="p-4 font-bold">฿50</td>
                        <td className="p-4 flex gap-2">
                            <button className="bg-green-500 text-white px-3 py-1 rounded hover:bg-green-600">✔</button>
                            <button className="bg-red-500 text-white px-3 py-1 rounded hover:bg-red-600">✖</button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        {/* Display Preview */}
        <div className="bg-black rounded-xl shadow-sm overflow-hidden flex flex-col">
             <div className="bg-gray-900 p-2 text-white text-xs text-center">Live Preview</div>
             <div className="flex-1 flex items-center justify-center text-gray-500 text-sm p-10 border border-gray-800 m-4 rounded">
                [ จอจำลอง ]
             </div>
             <button className="bg-red-600 text-white py-3 font-bold hover:bg-red-700">🛑 Emergency Stop</button>
        </div>

      </div>
    </div>
  );
}
"""
    }
}

def create_pages():
    print("🚀 Generating additional UPZone pages...")
    
    for folder_path, files in new_pages.items():
        # สร้าง Path เต็ม
        full_folder_path = os.path.join(BASE_DIR, folder_path)
        
        # สร้าง Folder
        os.makedirs(full_folder_path, exist_ok=True)
        
        # สร้างไฟล์
        for filename, content in files.items():
            file_path = os.path.join(full_folder_path, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   📄 Created: {folder_path}/{filename}")

    print("\n✅ New pages created! No restart needed (Next.js is smart).")

if __name__ == "__main__":
    create_pages()