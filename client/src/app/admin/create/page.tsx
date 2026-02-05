'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function CreateShop() {
  const router = useRouter();
  const [formData, setFormData] = useState({ name: '', slug: '', price_song: 20, price_image: 50 });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
        const res = await fetch('http://localhost:5000/api/admin/shops', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: formData.name,
                slug: formData.slug,
                pricing: {
                    song: parseInt(formData.price_song as any),
                    image: parseInt(formData.price_image as any),
                    message: 0
                }
            })
        });

        const data = await res.json();
        if (data.success) {
            alert("✅ สร้างร้านใหม่สำเร็จ!");
            router.push('/admin');
        } else {
            alert("❌ " + data.message);
        }
    } catch (err) {
        alert("Error connecting server");
    } finally {
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-6">
      <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-slate-800">🏪 สร้างร้านใหม่</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label className="block text-sm text-slate-500 mb-1">ชื่อร้าน</label>
                <input required type="text" placeholder="เช่น Relax Bar" className="w-full border p-3 rounded-lg"
                    onChange={(e) => setFormData({...formData, name: e.target.value})} />
            </div>
            
            <div>
                <label className="block text-sm text-slate-500 mb-1">URL ร้าน (ภาษาอังกฤษ ห้ามเว้นวรรค)</label>
                <div className="flex">
                    <span className="bg-slate-200 p-3 rounded-l-lg text-slate-500 text-sm">upzone.com/r/</span>
                    <input required type="text" placeholder="relax-bar" className="w-full border p-3 rounded-r-lg font-mono text-blue-600"
                        onChange={(e) => setFormData({...formData, slug: e.target.value})} />
                </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
                <div>
                    <label className="block text-sm text-slate-500 mb-1">ราคาขอเพลง</label>
                    <input type="number" value={formData.price_song} className="w-full border p-3 rounded-lg"
                        onChange={(e) => setFormData({...formData, price_song: parseInt(e.target.value)})} />
                </div>
                <div>
                    <label className="block text-sm text-slate-500 mb-1">ราคาขึ้นรูป</label>
                    <input type="number" value={formData.price_image} className="w-full border p-3 rounded-lg"
                        onChange={(e) => setFormData({...formData, price_image: parseInt(e.target.value)})} />
                </div>
            </div>

            <button disabled={loading} type="submit" className="w-full bg-blue-600 text-white py-3 rounded-xl font-bold hover:bg-blue-700 transition mt-4">
                {loading ? 'กำลังสร้าง...' : 'สร้างร้านทันที'}
            </button>
            <button type="button" onClick={() => router.back()} className="w-full text-slate-400 py-2">ยกเลิก</button>
        </form>
      </div>
    </div>
  );
}