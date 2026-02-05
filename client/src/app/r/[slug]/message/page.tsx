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