'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function SongRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [formData, setFormData] = useState({ title: '', artist: '', note: '' });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
        // สร้าง Request (สถานะ Unpaid)
        const res = await fetch('http://localhost:5000/api/requests', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                shop_slug: params.slug,
                type: 'song',
                price: 20,
                content: formData
            })
        });

        const data = await res.json();
        
        if (data.success) {
            // 👉 Redirect ไปหน้าจ่ายเงิน
            router.push(`/r/${params.slug}/payment/${data.data._id}`);
        }
    } catch (err) {
        console.error(err);
        alert("Error connecting to server");
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center">🎵 ขอเพลง</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
            <input required type="text" placeholder="ชื่อเพลง" className="w-full bg-slate-800 p-4 rounded-xl"
                onChange={(e) => setFormData({...formData, title: e.target.value})} />
            <input type="text" placeholder="ศิลปิน" className="w-full bg-slate-800 p-4 rounded-xl"
                onChange={(e) => setFormData({...formData, artist: e.target.value})} />
            <input type="text" placeholder="ข้อความ" className="w-full bg-slate-800 p-4 rounded-xl"
                onChange={(e) => setFormData({...formData, note: e.target.value})} />

            <button disabled={loading} type="submit" className="w-full bg-purple-600 p-4 rounded-xl font-bold">
                {loading ? 'กำลังสร้างรายการ...' : 'ต่อไป (ชำระเงิน)'}
            </button>
            <button type="button" onClick={() => router.back()} className="w-full p-4 text-slate-400">ยกเลิก</button>
        </form>
      </div>
    </div>
  );
}