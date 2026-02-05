import os

# --- PATH CONFIG ---
BACKEND_DIR = os.getcwd()  # อยู่ที่ root folder
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

# --- FILE CONTENTS ---
files_to_create = {
    # ==========================
    # 🟢 BACKEND (API & Logic)
    # ==========================
    
    # 1. สร้าง Model สำหรับ Request (Song/Image)
    "src/models/Request.js": """
const mongoose = require('mongoose');

const requestSchema = new mongoose.Schema({
    shop_slug: { type: String, required: true }, // ผูกกับร้านผ่าน Slug ง่ายๆ
    type: { type: String, enum: ['song', 'image', 'message'], required: true },
    content: {
        title: String,    // ชื่อเพลง
        artist: String,   // ศิลปิน
        note: String,     // ข้อความ
        image_url: String
    },
    status: { type: String, enum: ['pending', 'approved', 'rejected', 'played'], default: 'pending' },
    price: { type: Number, default: 0 }
}, { timestamps: true });

module.exports = mongoose.model('Request', requestSchema);
""",

    # 2. สร้าง Controller (Logic รับข้อมูล/ดึงข้อมูล)
    "src/controllers/requestController.js": """
const Request = require('../models/Request');

// ฝั่งลูกค้า: ส่งคำขอเพลง
exports.createRequest = async (req, res) => {
    try {
        const { shop_slug, type, content, price } = req.body;
        
        // บันทึกลง DB
        const newRequest = await Request.create({
            shop_slug,
            type,
            content,
            price,
            status: 'pending'
        });

        res.status(201).json({ success: true, data: newRequest });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// ฝั่งร้านค้า: ดึงคิวทั้งหมด
exports.getRequestsByShop = async (req, res) => {
    try {
        const { slug } = req.params;
        const requests = await Request.find({ shop_slug: slug }).sort({ createdAt: -1 });
        res.json({ success: true, data: requests });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};
""",

    # 3. สร้าง Routes (URL)
    "src/routes/requestRoutes.js": """
const express = require('express');
const router = express.Router();
const { createRequest, getRequestsByShop } = require('../controllers/requestController');

router.post('/', createRequest);          // POST /api/requests (สร้าง)
router.get('/:slug', getRequestsByShop);  // GET /api/requests/:slug (ดึง)

module.exports = router;
""",

    # 4. อัปเดต server.js ให้รู้จัก Route ใหม่ (เขียนทับไฟล์เดิม)
    "server.js": """
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const connectDB = require('./src/config/db');

// Connect Database
connectDB();

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// Routes
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes')); // <--- เพิ่มบรรทัดนี้

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
    console.log(`🔥 Server running on port ${PORT}`);
    console.log(`   --> Shop API: http://localhost:${PORT}/api/shop/space-bar`);
    console.log(`   --> Request API: http://localhost:${PORT}/api/requests`);
});
"""
}

# ==========================
# 🟠 FRONTEND (Client Logic)
# ==========================
frontend_files_update = {
    # 1. อัปเดตหน้าขอเพลง ให้ยิง API จริง
    "src/app/r/[slug]/song/page.tsx": """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function SongRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  
  // State เก็บข้อมูลฟอร์ม
  const [formData, setFormData] = useState({ title: '', artist: '', note: '' });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
        // ยิง API ไปที่ Backend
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

        if (res.ok) {
            alert("✅ ส่งคำขอเรียบร้อย! (Saved to MongoDB)");
            router.push(`/r/${params.slug}`);
        } else {
            alert("❌ เกิดข้อผิดพลาด");
        }
    } catch (err) {
        console.error(err);
        alert("เชื่อมต่อ Server ไม่ได้");
    } finally {
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center">🎵 ขอเพลง (Real System)</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label className="block text-sm text-gray-400 mb-1">ชื่อเพลง</label>
                <input 
                    required 
                    type="text" 
                    value={formData.title}
                    onChange={(e) => setFormData({...formData, title: e.target.value})}
                    placeholder="เช่น ทรงอย่างแบด" 
                    className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" 
                />
            </div>
            <div>
                <label className="block text-sm text-gray-400 mb-1">ศิลปิน</label>
                <input 
                    type="text" 
                    value={formData.artist}
                    onChange={(e) => setFormData({...formData, artist: e.target.value})}
                    placeholder="เช่น Paper Planes" 
                    className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" 
                />
            </div>
            <div>
                <label className="block text-sm text-gray-400 mb-1">ข้อความ</label>
                <input 
                    type="text" 
                    value={formData.note}
                    onChange={(e) => setFormData({...formData, note: e.target.value})}
                    placeholder="ข้อความถึงดีเจ" 
                    className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" 
                />
            </div>

            <div className="pt-4">
                <button disabled={loading} type="submit" className="w-full bg-gradient-to-r from-purple-600 to-indigo-600 p-4 rounded-xl font-bold text-lg hover:opacity-90 transition disabled:opacity-50">
                    {loading ? 'กำลังบันทึก...' : '💸 ส่งคำขอ (20 บาท)'}
                </button>
                <button type="button" onClick={() => router.back()} className="w-full mt-3 p-4 rounded-xl text-slate-400 hover:text-white transition">
                    ยกเลิก
                </button>
            </div>
        </form>
      </div>
    </div>
  );
}
""",

    # 2. อัปเดต Dashboard ให้ดึงข้อมูลจริงมาโชว์
    "src/app/shop/dashboard/page.tsx": """
'use client';
import { useEffect, useState } from 'react';

export default function ShopDashboard() {
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // ดึงข้อมูลเมื่อหน้าเว็บโหลด
  useEffect(() => {
    fetchRequests();
    // ตั้งเวลาให้ดึงใหม่ทุก 5 วินาที (Polling)
    const interval = setInterval(fetchRequests, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchRequests = async () => {
    try {
        // ดึงจากร้าน space-bar (Demo)
        const res = await fetch('http://localhost:5000/api/requests/space-bar');
        const data = await res.json();
        if (data.success) {
            setRequests(data.data);
            setLoading(false);
        }
    } catch (err) {
        console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 font-sans text-gray-800">
      <nav className="bg-white shadow-sm p-4 flex justify-between items-center">
        <h1 className="font-bold text-xl text-purple-700">UPZone Shop Panel</h1>
        <div className="flex gap-4 text-sm">
            <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full">● Online</span>
            <span className="font-bold">Space Bar & Bistro</span>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
        
        {/* Stat Cards */}
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <h3 className="text-gray-500 text-sm">จำนวนคิวทั้งหมด</h3>
            <p className="text-3xl font-bold text-gray-900">{requests.length}</p>
        </div>

        {/* Queue List (Real Data) */}
        <div className="md:col-span-2 bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex justify-between items-center">
                <h2 className="font-bold">⏳ รายการรอดำเนินการ (Live Data)</h2>
                <button onClick={fetchRequests} className="text-sm text-purple-600 hover:underline">Refresh</button>
            </div>
            
            {loading ? (
                <div className="p-10 text-center text-gray-400">Loading...</div>
            ) : (
                <table className="w-full text-left text-sm">
                    <thead className="bg-gray-50 text-gray-500">
                        <tr>
                            <th className="p-4">เวลา</th>
                            <th className="p-4">ประเภท</th>
                            <th className="p-4">รายละเอียด</th>
                            <th className="p-4">สถานะ</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {requests.map((req) => (
                            <tr key={req._id}>
                                <td className="p-4 text-gray-400">
                                    {new Date(req.createdAt).toLocaleTimeString('th-TH', {hour: '2-digit', minute:'2-digit'})}
                                </td>
                                <td className="p-4">
                                    <span className={`px-2 py-1 rounded text-xs ${req.type === 'song' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'}`}>
                                        {req.type.toUpperCase()}
                                    </span>
                                </td>
                                <td className="p-4">
                                    <div className="font-bold">{req.content.title || req.content.image_url}</div>
                                    <div className="text-xs text-gray-500">{req.content.artist} - {req.content.note}</div>
                                </td>
                                <td className="p-4">
                                    <span className="bg-yellow-100 text-yellow-700 px-2 py-1 rounded-full text-xs">
                                        {req.status}
                                    </span>
                                </td>
                            </tr>
                        ))}
                        {requests.length === 0 && (
                            <tr>
                                <td colSpan={4} className="p-8 text-center text-gray-400">ยังไม่มีรายการใหม่...</td>
                            </tr>
                        )}
                    </tbody>
                </table>
            )}
        </div>
      </div>
    </div>
  );
}
"""
}

def update_system():
    print("🚀 Connecting Logic (Backend <-> Frontend)...")

    # 1. Update Backend Files
    for filename, content in files_to_create.items():
        path = os.path.join(BACKEND_DIR, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   🟢 Backend Updated: {filename}")

    # 2. Update Frontend Files
    for filename, content in frontend_files_update.items():
        path = os.path.join(FRONTEND_DIR, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   🟠 Frontend Updated: {filename}")

    print("\n✅ System Connected! RESTART SERVER NEEDED.")
    print("   👉 Please Restart 'npm run dev' in Backend Terminal.")

if __name__ == "__main__":
    update_system()