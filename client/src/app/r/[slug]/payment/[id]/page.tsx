'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function PaymentPage() {
  const params = useParams();
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return alert("กรุณาแนบสลิป");
    setLoading(true);

    const formData = new FormData();
    formData.append('image', file);
    formData.append('requestId', params.id as string);

    try {
        const res = await fetch('http://localhost:5000/api/payment/slip', {
            method: 'POST',
            body: formData
        });
        
        if (res.ok) {
            // รอดีเลย์จำลองการตรวจสลิปนิดหน่อย เพื่อความสมจริง
            setTimeout(() => {
                alert("✅ สลิปถูกต้อง! ส่งคำขอให้ร้านแล้ว");
                router.push(`/r/${params.slug}`);
            }, 2000);
        } else {
            alert("❌ ส่งสลิปไม่สำเร็จ");
            setLoading(false);
        }
    } catch (err) {
        console.error(err);
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6 flex flex-col items-center justify-center font-sans">
      <div className="bg-white text-black p-6 rounded-2xl w-full max-w-sm shadow-2xl">
        <h1 className="text-xl font-bold text-center mb-2">สแกนจ่ายเงิน</h1>
        <p className="text-center text-gray-500 text-sm mb-4">PromptPay QR Code</p>
        
        {/* Mockup QR Code */}
        <div className="bg-gray-200 aspect-square rounded-lg flex items-center justify-center mb-4 border-2 border-dashed border-gray-400">
            <span className="text-gray-400 text-4xl">QR</span>
        </div>

        <div className="text-center mb-6">
            <p className="text-2xl font-bold text-purple-600">20.00 THB</p>
            <p className="text-xs text-gray-400">ร้าน: {params.slug}</p>
        </div>

        <form onSubmit={handleUpload} className="space-y-4">
            <div className="border border-gray-300 rounded-lg p-3 bg-gray-50">
                <label className="block text-xs text-gray-500 mb-1">แนบสลิปโอนเงิน</label>
                <input 
                    type="file" 
                    accept="image/*"
                    onChange={(e) => e.target.files && setFile(e.target.files[0])}
                    className="w-full text-sm"
                />
            </div>

            <button disabled={loading} type="submit" className="w-full bg-purple-600 text-white py-3 rounded-xl font-bold hover:bg-purple-700 transition disabled:opacity-50">
                {loading ? '⏳ กำลังตรวจสอบสลิป...' : 'ยืนยันการโอนเงิน'}
            </button>
        </form>
      </div>
    </div>
  );
}