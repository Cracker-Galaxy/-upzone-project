import os

BACKEND_DIR = os.getcwd()
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

files_updates = {
    # ==============================
    # 👑 BACKEND: ADMIN LOGIC
    # ==============================
    
    # 1. Controller สำหรับ Admin (สร้างร้าน / ดูยอดรวม)
    "src/controllers/adminController.js": """
const Shop = require('../models/Shop');
const Request = require('../models/Request');

// ดูภาพรวมระบบ (รายได้รวม / จำนวนร้าน)
exports.getSystemStats = async (req, res) => {
    try {
        const shopCount = await Shop.countDocuments();
        const requestCount = await Request.countDocuments();
        
        // คำนวณรายได้รวม (Mockup: เอาทุก transaction มาบวกกัน)
        // ของจริงต้องแยก platform_fee ออกมา
        const requests = await Request.find({ status: { $in: ['played', 'approved'] } });
        const totalRevenue = requests.reduce((acc, curr) => acc + (curr.price || 0), 0);

        res.json({
            success: true,
            data: {
                shops: shopCount,
                requests: requestCount,
                revenue: totalRevenue
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// ดึงรายชื่อร้านทั้งหมด
exports.getAllShops = async (req, res) => {
    try {
        const shops = await Shop.find().sort({ createdAt: -1 });
        res.json({ success: true, data: shops });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// สร้างร้านใหม่ (Feature สำคัญของ SaaS)
exports.createShop = async (req, res) => {
    try {
        const { name, slug, pricing } = req.body;
        
        // เช็คว่า Slug ซ้ำไหม
        const existingShop = await Shop.findOne({ slug });
        if (existingShop) {
            return res.status(400).json({ success: false, message: 'URL ร้านนี้ถูกใช้ไปแล้ว' });
        }

        const newShop = await Shop.create({
            name,
            slug,
            pricing: pricing || { song: 20, message: 0, image: 50 },
            status: 'active'
        });

        res.status(201).json({ success: true, data: newShop });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};
""",

    # 2. Route Admin
    "src/routes/adminRoutes.js": """
const express = require('express');
const router = express.Router();
const { getSystemStats, getAllShops, createShop } = require('../controllers/adminController');

router.get('/stats', getSystemStats);
router.get('/shops', getAllShops);
router.post('/shops', createShop);

module.exports = router;
""",

    # 3. อัปเดต server.js ให้รู้จัก Admin Route
    "server.js": """
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const http = require('http');
const path = require('path');
const { Server } = require('socket.io');
const connectDB = require('./src/config/db');

connectDB();

const app = express();
const server = http.createServer(app);

const io = new Server(server, {
    cors: { origin: "*", methods: ["GET", "POST", "PUT"] }
});
app.set('io', io);

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// --- Routes ---
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes'));
app.use('/api/upload', require('./src/routes/uploadRoutes'));
app.use('/api/payment', require('./src/routes/paymentRoutes'));
app.use('/api/admin', require('./src/routes/adminRoutes')); // <--- เพิ่ม Route Admin

// Socket Connection
io.on('connection', (socket) => {
    console.log('⚡ Client connected:', socket.id);
    socket.on('join_shop', (slug) => {
        socket.join(slug);
        console.log(`🔌 Socket ${socket.id} joined room: ${slug}`);
    });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
    console.log(`🔥 UPZone Server running on port ${PORT}`);
    console.log(`   👑 Admin API Ready`);
});
""",

    # ==============================
    # 👑 FRONTEND: SUPER ADMIN PAGES
    # ==============================

    # 4. หน้า Dashboard รวม (Admin Panel)
    "src/app/admin/page.tsx": """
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
""",

    # 5. หน้าสร้างร้านใหม่ (Form)
    "src/app/admin/create/page.tsx": """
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
"""
}

def setup_admin():
    print("👑 Setting up Super Admin System...")
    
    # Update Backend
    for filename, content in files_updates.items():
        if not filename.startswith("src/app"):
            path = os.path.join(BACKEND_DIR, filename)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   🟢 Backend: {filename}")

    # Update Frontend
    for filename, content in files_updates.items():
        if filename.startswith("src/app"):
            path = os.path.join(FRONTEND_DIR, filename)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   🟠 Frontend: {filename}")

    print("\n✅ Admin Panel Ready!")
    print("⚠️  ACTION REQUIRED: Restart both servers")

if __name__ == "__main__":
    setup_admin()