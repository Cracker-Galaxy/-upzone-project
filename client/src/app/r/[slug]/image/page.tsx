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