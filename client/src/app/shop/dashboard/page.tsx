'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { io } from 'socket.io-client';
import { API_URL, SOCKET_URL } from '@/utils/config';

export default function ShopDashboard() {
  const router = useRouter();
  const [requests, setRequests] = useState<any[]>([]);
  const [shopSlug, setShopSlug] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('shopToken');
    const slug = localStorage.getItem('shopSlug');
    if (!token || !slug) { router.push('/shop/login'); return; }
    setShopSlug(slug);
    fetchRequests(slug);

    const socket = io(SOCKET_URL);
    socket.emit('join_shop', slug);
    socket.on('new_request', (newReq) => { setRequests(prev => [newReq, ...prev]); });
    return () => { socket.disconnect(); };
  }, []);

  const fetchRequests = async (slug: string) => {
    try {
        const res = await fetch(`${API_URL}/api/requests/${slug}`);
        const data = await res.json();
        if (data.success) { setRequests(data.data); setLoading(false); }
    } catch (err) { console.error(err); }
  };

  const handlePlay = async (id: string) => {
    await fetch(`${API_URL}/api/requests/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: 'played' })
    });
    setRequests(prev => prev.map(req => req._id === id ? {...req, status: 'played'} : req));
  };

  const handleLogout = () => { localStorage.clear(); router.push('/shop/login'); };

  if (loading) return <div className="p-10 text-center">Checking permission...</div>;

  return (
    <div className="min-h-screen bg-gray-100 font-sans text-gray-800 p-6">
      <nav className="bg-white shadow-sm p-4 rounded-xl mb-6 flex justify-between items-center">
        <div><h1 className="font-bold text-xl text-purple-700">UPZone Control</h1><p className="text-xs text-gray-400">Shop: {shopSlug}</p></div>
        <button onClick={handleLogout} className="text-sm text-red-500 border border-red-200 px-3 py-1 rounded hover:bg-red-50">Logout</button>
      </nav>
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="p-4 border-b border-gray-100 bg-gray-50 flex justify-between"><h2 className="font-bold text-lg">⏳ คิวรอขึ้นจอ</h2><span className="bg-purple-100 text-purple-600 px-2 py-1 rounded text-xs">{requests.length} รายการ</span></div>
        <table className="w-full text-left"><thead className="bg-gray-100 text-gray-500"><tr><th className="p-4">เวลา</th><th className="p-4">ประเภท</th><th className="p-4">รายละเอียด</th><th className="p-4 text-right">Action</th></tr></thead><tbody className="divide-y divide-gray-100">{requests.map((req) => (<tr key={req._id} className={req.status === 'played' ? 'bg-purple-50 opacity-50' : ''}><td className="p-4 text-xs text-gray-400">{new Date(req.createdAt).toLocaleTimeString('th-TH', {hour:'2-digit', minute:'2-digit'})}</td><td className="p-4"><span className={`px-2 py-1 rounded text-xs uppercase font-bold ${req.type === 'song' ? 'bg-purple-100 text-purple-700' : req.type === 'image' ? 'bg-pink-100 text-pink-700' : 'bg-blue-100 text-blue-700'}`}>{req.type}</span></td><td className="p-4"><div className="font-bold text-lg">{req.content.title || req.content.note}</div><div className="text-gray-500">{req.content.artist}</div>{req.slip_url && <a href={req.slip_url} target="_blank" className="text-xs text-green-600 underline">ดูสลิป</a>}</td><td className="p-4 text-right">{req.status !== 'played' && (<button onClick={() => handlePlay(req._id)} className="bg-purple-600 text-white px-4 py-2 rounded-lg shadow-lg hover:bg-purple-700 transition">🚀 ขึ้นจอ</button>)}</td></tr>))}</tbody></table>
      </div>
    </div>
  );
}