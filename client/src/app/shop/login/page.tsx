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