import os

BACKEND_DIR = os.getcwd()
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

files_updates = {
    # ==============================
    # 💰 BACKEND: PAYMENT LOGIC
    # ==============================
    
    # 1. อัปเดต Model ให้มีสถานะการจ่ายเงิน
    "src/models/Request.js": """
const mongoose = require('mongoose');

const requestSchema = new mongoose.Schema({
    shop_slug: { type: String, required: true },
    type: { type: String, enum: ['song', 'image', 'message'], required: true },
    content: {
        title: String,
        artist: String,
        note: String,
        image_url: String
    },
    status: { 
        type: String, 
        enum: ['unpaid', 'pending', 'approved', 'rejected', 'played'], 
        default: 'unpaid' // เริ่มต้นเป็น 'ยังไม่จ่าย'
    },
    price: { type: Number, default: 0 },
    slip_url: String // เก็บรูปสลิป
}, { timestamps: true });

module.exports = mongoose.model('Request', requestSchema);
""",

    # 2. เพิ่ม API อัปโหลดสลิปและตรวจสอบ (Simulation)
    "src/controllers/paymentController.js": """
const Request = require('../models/Request');

// แจ้งชำระเงิน (อัปโหลดสลิป)
exports.submitSlip = async (req, res) => {
    try {
        const { requestId } = req.body;
        
        // ตรวจสอบว่ามีไฟล์สลิปไหม (ใช้ Middleware upload ตัวเดิม)
        if (!req.file) return res.status(400).json({ success: false, message: 'Slip is required' });

        const slipUrl = `http://localhost:5000/uploads/${req.file.filename}`;

        // 🔥 SIMULATION: จำลองการตรวจสลิป (ดีเลย์ 2 วินาที)
        // ในระบบจริงตรงนี้จะยิงไป SlipOK / EasySlip API
        setTimeout(async () => {
            const updatedRequest = await Request.findByIdAndUpdate(requestId, {
                status: 'pending', // เปลี่ยนสถานะเป็น รอร้านอนุมัติ
                slip_url: slipUrl
            }, { new: true });

            // Trigger Socket บอกร้านว่า "มีเงินเข้า!"
            if(updatedRequest) {
                req.app.get('io').to(updatedRequest.shop_slug).emit('new_request', updatedRequest);
            }
        }, 2000);

        res.json({ success: true, message: 'Verifying slip...', slip_url: slipUrl });

    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};
""",

    # 3. เพิ่ม Route Payment
    "src/routes/paymentRoutes.js": """
const express = require('express');
const router = express.Router();
const { submitSlip } = require('../controllers/paymentController');
const { uploadMiddleware } = require('../controllers/uploadController'); // ใช้ตัว upload เดิม

router.post('/slip', uploadMiddleware, submitSlip);

module.exports = router;
""",

    # 4. อัปเดต server.js ให้รู้จัก Payment Route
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
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// Routes
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes'));
app.use('/api/upload', require('./src/routes/uploadRoutes'));
app.use('/api/payment', require('./src/routes/paymentRoutes')); // <--- New Route

io.on('connection', (socket) => {
    console.log('⚡ Client connected:', socket.id);
    socket.on('join_shop', (slug) => socket.join(slug));
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
    console.log(`🔥 Server running on port ${PORT}`);
});
""",

    # ==============================
    # 💳 FRONTEND: PAYMENT PAGES
    # ==============================

    # 5. สร้างหน้า Payment (Scan QR + Upload)
    "src/app/r/[slug]/payment/[id]/page.tsx": """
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
""",

    # 6. แก้หน้าขอเพลง ให้ Redirect ไปหน้า Payment แทนการจบเลย
    "src/app/r/[slug]/song/page.tsx": """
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
"""
}

def setup_payment():
    print("💰 Setting up Payment Gateway (Mockup)...")
    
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

    print("\n✅ Payment System Ready!")
    print("⚠️  ACTION REQUIRED: Restart both servers (Backend & Frontend)")

if __name__ == "__main__":
    setup_payment()