'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';

export default function AdminDashboard() {
  const [stats, setStats] = useState<any>(null);
  const [shops, setShops] = useState<any[]>([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
        const statsRes = await fetch('http://localhost:5000/api/admin/stats');
        const shopsRes = await fetch('http://localhost:5000/api/admin/shops');
        
        const statsData = await statsRes.json();
        const shopsData = await shopsRes.json();

        if (statsData.success) setStats(statsData.data);
        if (shopsData.success) setShops(shopsData.data);
    } catch (err) {
        console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 font-sans text-slate-800">
      {/* Top Bar */}
      <div className="bg-slate-900 text-white p-4 shadow-md flex justify-between items-center">
        <h1 className="text-xl font-bold bg-gradient-to-r from-yellow-400 to-yellow-600 text-transparent bg-clip-text">
            👑 UPZone Super Admin
        </h1>
        <div className="text-sm text-slate-400">Owner Mode</div>
      </div>

      <div className="max-w-7xl mx-auto p-8">
        
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
                <p className="text-slate-500 text-sm">รายได้รวมทั้งระบบ</p>
                <h2 className="text-4xl font-bold text-green-600">฿ {stats?.revenue.toLocaleString() || 0}</h2>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
                <p className="text-slate-500 text-sm">จำนวนร้านค้าทั้งหมด</p>
                <h2 className="text-4xl font-bold text-blue-600">{stats?.shops || 0}</h2>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
                <p className="text-slate-500 text-sm">จำนวน Transaction</p>
                <h2 className="text-4xl font-bold text-purple-600">{stats?.requests || 0}</h2>
            </div>
        </div>

        {/* Action Bar */}
        <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold">📂 รายชื่อร้านค้า (Shops)</h2>
            <Link href="/admin/create" className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-bold shadow-lg transition">
                + สร้างร้านใหม่
            </Link>
        </div>

        {/* Shops Table */}
        <div className="bg-white rounded-xl shadow-sm overflow-hidden border border-slate-200">
            <table className="w-full text-left">
                <thead className="bg-slate-50 text-slate-500 border-b border-slate-200">
                    <tr>
                        <th className="p-4">ชื่อร้าน</th>
                        <th className="p-4">URL (Slug)</th>
                        <th className="p-4">สถานะ</th>
                        <th className="p-4 text-right">Action</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                    {shops.map((shop) => (
                        <tr key={shop._id} className="hover:bg-slate-50">
                            <td className="p-4 font-bold">{shop.name}</td>
                            <td className="p-4 text-blue-600">/r/{shop.slug}</td>
                            <td className="p-4">
                                <span className="bg-green-100 text-green-700 px-2 py-1 rounded-full text-xs">Active</span>
                            </td>
                            <td className="p-4 text-right flex justify-end gap-2">
                                <a href={`/r/${shop.slug}`} target="_blank" className="text-xs bg-slate-200 px-3 py-1 rounded hover:bg-slate-300">หน้าลูกค้า</a>
                                <a href={`/shop/dashboard`} target="_blank" className="text-xs bg-purple-100 text-purple-700 px-3 py-1 rounded hover:bg-purple-200">หลังบ้าน</a>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>

      </div>
    </div>
  );
}