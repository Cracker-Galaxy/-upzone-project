import os

BACKEND_DIR = os.getcwd()
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

files_updates = {
    # ==============================
    # 🔌 BACKEND: SETUP SOCKET.IO
    # ==============================
    
    # 1. แก้ไข server.js ให้รองรับ WebSocket
    "server.js": """
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const http = require('http'); // เพิ่ม HTTP Server
const { Server } = require('socket.io'); // เพิ่ม Socket.io
const connectDB = require('./src/config/db');

// Connect Database
connectDB();

const app = express();
const server = http.createServer(app); // Wrap Express with HTTP

// Setup Socket.io
const io = new Server(server, {
    cors: {
        origin: "http://localhost:3000", // อนุญาต Frontend
        methods: ["GET", "POST"]
    }
});

// แชร์ io instance ให้ทุก route ใช้ได้ (req.app.get('io'))
app.set('io', io);

// Socket Connection Logic
io.on('connection', (socket) => {
    console.log('⚡ Client connected:', socket.id);
    
    // เข้าร่วมห้องตามชื่อร้าน (แยกจอร้านใครร้านมัน)
    socket.on('join_shop', (slug) => {
        socket.join(slug);
        console.log(`🔌 Socket ${socket.id} joined room: ${slug}`);
    });

    socket.on('disconnect', () => {
        console.log('❌ Client disconnected');
    });
});

// Middleware
app.use(cors());
app.use(express.json());

// Routes
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes'));

const PORT = process.env.PORT || 5000;

// เปลี่ยนจาก app.listen เป็น server.listen
server.listen(PORT, () => {
    console.log(`🔥 Real-time Server running on port ${PORT}`);
});
""",

    # 2. เพิ่ม Logic "อนุมัติ" ใน Controller
    "src/controllers/requestController.js": """
const Request = require('../models/Request');

// Create Request (ลูกค้าขอ)
exports.createRequest = async (req, res) => {
    try {
        const { shop_slug, type, content, price } = req.body;
        const newRequest = await Request.create({ shop_slug, type, content, price, status: 'pending' });
        
        // แจ้งเตือนร้านค้าทันที (Optional: ถ้าทำ Dashboard Real-time ด้วย)
        req.app.get('io').to(shop_slug).emit('new_request', newRequest);

        res.status(201).json({ success: true, data: newRequest });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// Get Requests (ร้านดู)
exports.getRequestsByShop = async (req, res) => {
    try {
        const { slug } = req.params;
        const requests = await Request.find({ shop_slug: slug }).sort({ createdAt: -1 });
        res.json({ success: true, data: requests });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// Approve/Play Request (ร้านกดขึ้นจอ) -> ยิง Socket
exports.updateStatus = async (req, res) => {
    try {
        const { id } = req.params;
        const { status } = req.body; // status = 'played'
        
        const request = await Request.findByIdAndUpdate(id, { status }, { new: true });
        
        if (status === 'played') {
            // 🔥 The Magic: สั่งให้จอ Display เปลี่ยนทันที
            req.app.get('io').to(request.shop_slug).emit('play_now', request);
        }

        res.json({ success: true, data: request });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};
""",

    # 3. เพิ่ม Route สำหรับ Update Status
    "src/routes/requestRoutes.js": """
const express = require('express');
const router = express.Router();
const { createRequest, getRequestsByShop, updateStatus } = require('../controllers/requestController');

router.post('/', createRequest);
router.get('/:slug', getRequestsByShop);
router.put('/:id/status', updateStatus); // <--- เพิ่ม Route นี้

module.exports = router;
""",

    # ==============================
    # 📺 FRONTEND: REAL-TIME DISPLAY
    # ==============================
    
    # 4. แก้หน้า Display ให้รับ Socket
    "src/app/display/[slug]/page.tsx": """
'use client';
import { useParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { io } from 'socket.io-client';

const SOCKET_URL = 'http://localhost:5000';

export default function DisplayPage() {
  const params = useParams();
  const [current, setCurrent] = useState<any>(null);

  useEffect(() => {
    // 1. เชื่อมต่อ Socket
    const socket = io(SOCKET_URL);
    
    // 2. เข้าห้องร้านตัวเอง
    if (params.slug) {
        socket.emit('join_shop', params.slug);
    }

    // 3. รอรับคำสั่ง 'play_now'
    socket.on('play_now', (data) => {
        console.log("New Content:", data);
        setCurrent(data);
    });

    return () => { socket.disconnect(); };
  }, [params.slug]);

  return (
    <div className="min-h-screen bg-green-500 overflow-hidden relative font-sans flex items-end justify-center pb-10">
      
      <div className="absolute top-4 right-4 bg-black/50 text-white px-4 py-2 rounded-full text-sm">
        🔴 Live Socket: {params.slug}
      </div>

      {!current ? (
          <div className="bg-black/80 text-white p-6 rounded-2xl animate-pulse">
            waiting for content...
          </div>
      ) : (
          /* --- OVERLAY AREA --- */
          <div className="bg-black/90 text-white p-8 rounded-3xl border-l-8 border-purple-500 shadow-2xl w-3/4 flex items-center gap-6 animate-slide-up">
            {current.type === 'song' ? (
                <>
                    <div className="w-24 h-24 bg-purple-600 rounded-full flex items-center justify-center text-5xl animate-spin-slow">
                        🎵
                    </div>
                    <div>
                        <p className="text-gray-400 text-sm uppercase tracking-wider mb-1">Now Playing</p>
                        <h1 className="text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400 mb-2">
                            {current.content.title}
                        </h1>
                        <p className="text-2xl text-white">{current.content.artist}</p>
                        {current.content.note && <p className="text-gray-400 mt-2 text-sm">💬 "{current.content.note}"</p>}
                    </div>
                </>
            ) : (
                /* กรณีเป็นรูปภาพ (ถ้ามี) */
                <div className="text-center w-full">
                    <h1 className="text-3xl font-bold mb-2">📸 Photo Request</h1>
                    <p>{current.content.note}</p>
                </div>
            )}
          </div>
      )}
    </div>
  );
}
""",

    # 5. แก้ Dashboard ให้มีปุ่มกด "ขึ้นจอ"
    "src/app/shop/dashboard/page.tsx": """
'use client';
import { useEffect, useState } from 'react';

export default function ShopDashboard() {
  const [requests, setRequests] = useState<any[]>([]);

  const fetchRequests = async () => {
    const res = await fetch('http://localhost:5000/api/requests/space-bar');
    const data = await res.json();
    if (data.success) setRequests(data.data);
  };

  useEffect(() => {
    fetchRequests();
    const interval = setInterval(fetchRequests, 3000);
    return () => clearInterval(interval);
  }, []);

  // ฟังก์ชันกดปุ่ม "ขึ้นจอ"
  const handlePlay = async (id: string) => {
    await fetch(`http://localhost:5000/api/requests/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: 'played' })
    });
    fetchRequests(); // รีโหลดตาราง
  };

  return (
    <div className="min-h-screen bg-gray-100 font-sans text-gray-800 p-6">
      <nav className="bg-white shadow-sm p-4 rounded-xl mb-6 flex justify-between">
        <h1 className="font-bold text-xl text-purple-700">UPZone Control</h1>
        <div className="text-green-600 font-bold">● System Online</div>
      </nav>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="p-4 border-b border-gray-100 bg-gray-50">
            <h2 className="font-bold text-lg">⏳ คิวรอขึ้นจอ</h2>
        </div>
        <table className="w-full text-left">
            <thead className="bg-gray-100 text-gray-500">
                <tr>
                    <th className="p-4">เวลา</th>
                    <th className="p-4">เพลง / ข้อความ</th>
                    <th className="p-4">สถานะ</th>
                    <th className="p-4 text-right">ควบคุม</th>
                </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
                {requests.map((req) => (
                    <tr key={req._id} className={req.status === 'played' ? 'bg-purple-50' : ''}>
                        <td className="p-4 text-gray-400 text-sm">
                            {new Date(req.createdAt).toLocaleTimeString('th-TH', {hour:'2-digit', minute:'2-digit'})}
                        </td>
                        <td className="p-4">
                            <div className="font-bold text-lg">{req.content.title}</div>
                            <div className="text-gray-500">{req.content.artist}</div>
                            {req.content.note && <div className="text-xs text-purple-600 mt-1">💬 {req.content.note}</div>}
                        </td>
                        <td className="p-4">
                            <span className={`px-2 py-1 rounded text-xs ${req.status === 'played' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                {req.status.toUpperCase()}
                            </span>
                        </td>
                        <td className="p-4 text-right">
                            {req.status !== 'played' && (
                                <button 
                                    onClick={() => handlePlay(req._id)}
                                    className="bg-purple-600 text-white px-6 py-2 rounded-lg font-bold hover:bg-purple-700 shadow-lg hover:shadow-purple-500/30 transition active:scale-95"
                                >
                                    🚀 ขึ้นจอ
                                </button>
                            )}
                        </td>
                    </tr>
                ))}
            </tbody>
        </table>
      </div>
    </div>
  );
}
"""
}

def setup_realtime():
    print("⚡ Installing Real-time Capabilities (Socket.io)...")
    
    # 1. Update Backend
    for filename, content in files_updates.items():
        if not filename.startswith("src/app"): # แยกไฟล์ Backend
            path = os.path.join(BACKEND_DIR, filename)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   🟢 Backend Logic Updated: {filename}")

    # 2. Update Frontend
    for filename, content in files_updates.items():
        if filename.startswith("src/app"): # แยกไฟล์ Frontend
            path = os.path.join(FRONTEND_DIR, filename)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   🟠 Frontend Logic Updated: {filename}")

    print("\n✅ Setup Complete!")
    print("⚠️  ACTION REQUIRED: Install Socket Packages manually.")

if __name__ == "__main__":
    setup_realtime()