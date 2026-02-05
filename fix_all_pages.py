import os

FRONTEND_DIR = os.path.join(os.getcwd(), "client")

files_to_fix = {
    # 1. หน้า Login (สำคัญมาก)
    "src/app/shop/login/page.tsx": """
'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function ShopLogin() {
  const router = useRouter();
  const [formData, setFormData] = useState({ slug: '', password: '' });
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
        const res = await fetch('http://localhost:5000/api/auth/login', {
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
        } else {
            alert("❌ " + data.message);
        }
    } catch (err) { alert("Login Error"); } 
    finally { setLoading(false); }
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
""",
    # 2. หน้า Upload รูป (แก้ 404 รูปที่ 2)
    "src/app/r/[slug]/image/page.tsx": """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function ImageRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [caption, setCaption] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return alert("เลือกรูปก่อนครับ");
    setLoading(true);
    try {
        const formData = new FormData();
        formData.append('image', file);
        const uploadRes = await fetch('http://localhost:5000/api/upload', { method: 'POST', body: formData });
        const uploadData = await uploadRes.json();
        
        if (uploadData.success) {
            await fetch('http://localhost:5000/api/requests', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    shop_slug: params.slug, type: 'image', price: 50,
                    content: { image_url: uploadData.url, note: caption }
                })
            });
            alert("✅ ส่งรูปเรียบร้อย!");
            router.push(`/r/${params.slug}`);
        }
    } catch (err) { alert("Error"); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen bg-black text-white p-6 flex flex-col items-center">
      <h1 className="text-2xl font-bold mb-6">📸 ส่งรูปขึ้นจอ</h1>
      <form onSubmit={handleSubmit} className="w-full max-w-md space-y-4">
        <input type="file" onChange={(e) => e.target.files && setFile(e.target.files[0])} className="block w-full text-sm text-slate-500 file:bg-purple-600 file:text-white file:px-4 file:py-2 file:rounded-full"/>
        <input type="text" placeholder="แคปชั่น..." className="w-full bg-slate-800 p-3 rounded text-white" onChange={(e) => setCaption(e.target.value)}/>
        <button disabled={loading} type="submit" className="w-full bg-purple-600 p-3 rounded font-bold">{loading ? '...' : 'ส่งรูป (50บ.)'}</button>
      </form>
    </div>
  );
}
"""
}

def fix_all():
    print("🔧 Fixing missing pages...")
    for filename, content in files_to_fix.items():
        path = os.path.join(FRONTEND_DIR, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   ✅ Created/Updated: {filename}")
    print("\n✅ All pages fixed! PLEASE RESTART 'npm run dev' on Frontend.")

if __name__ == "__main__":
    fix_all()