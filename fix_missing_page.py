import os

# ระบุตำแหน่งโฟลเดอร์ client
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

# เนื้อหาของหน้า Upload Image
image_page_content = """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function ImageRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [caption, setCaption] = useState('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return alert("กรุณาเลือกรูปภาพ");
    
    setLoading(true);

    try {
        const formData = new FormData();
        formData.append('image', file);
        
        // 1. Upload
        const uploadRes = await fetch('http://localhost:5000/api/upload', {
            method: 'POST',
            body: formData
        });
        const uploadData = await uploadRes.json();
        
        if (!uploadData.success) throw new Error("Upload Failed");

        // 2. Submit Request
        const res = await fetch('http://localhost:5000/api/requests', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                shop_slug: params.slug,
                type: 'image',
                price: 50,
                content: {
                    image_url: uploadData.url,
                    note: caption
                }
            })
        });

        if (res.ok) {
            alert("✅ ส่งรูปเรียบร้อย!");
            router.push(`/r/${params.slug}`);
        }
    } catch (err) {
        console.error(err);
        alert("เกิดข้อผิดพลาดในการส่งข้อมูล (เช็ค Backend Port 5000)");
    } finally {
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center">📸 ส่งรูปขึ้นจอ</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            
            <div className="bg-slate-800 border-2 border-dashed border-slate-600 rounded-xl p-8 text-center cursor-pointer hover:border-purple-500 transition relative">
                <input 
                    type="file" 
                    accept="image/*" 
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                {file ? (
                    <div className="text-green-400 font-bold">✅ เลือกรูป: {file.name}</div>
                ) : (
                    <div className="text-slate-400">
                        <span className="text-2xl block mb-2">📂</span>
                        จิ้มเพื่อเลือกรูป
                    </div>
                )}
            </div>

            <input 
                type="text" 
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                placeholder="แคปชั่น..." 
                className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" 
            />

            <button disabled={loading} type="submit" className="w-full mt-4 bg-gradient-to-r from-pink-600 to-purple-600 p-4 rounded-xl font-bold text-lg hover:opacity-90 transition disabled:opacity-50">
                {loading ? 'กำลังอัปโหลด...' : '💸 จ่าย 50 บาท & ส่งรูป'}
            </button>
            
            <button type="button" onClick={() => router.back()} className="w-full p-4 text-slate-400 hover:text-white">
                ยกเลิก
            </button>
        </form>
      </div>
    </div>
  );
}
"""

def fix_page():
    # สร้าง Path ไปยังโฟลเดอร์ image
    target_dir = os.path.join(FRONTEND_DIR, "src/app/r/[slug]/image")
    os.makedirs(target_dir, exist_ok=True) # สร้างโฟลเดอร์ถ้ายั่งไม่มี

    target_file = os.path.join(target_dir, "page.tsx")
    
    print(f"🔧 Creating Image Page at: {target_file}")
    
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(image_page_content.strip())
        
    print("✅ Image Page Created! Please Restart Server.")

if __name__ == "__main__":
    fix_page()