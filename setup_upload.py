import os

BACKEND_DIR = os.getcwd()
FRONTEND_DIR = os.path.join(os.getcwd(), "client")

# สร้างโฟลเดอร์สำหรับเก็บรูป (ถ้ายังไม่มี)
uploads_dir = os.path.join(BACKEND_DIR, "uploads")
os.makedirs(uploads_dir, exist_ok=True)

files_updates = {
    # ==============================
    # 📤 BACKEND: UPLOAD LOGIC
    # ==============================
    
    # 1. สร้าง Controller สำหรับ Upload
    "src/controllers/uploadController.js": """
const multer = require('multer');
const path = require('path');

// ตั้งค่าที่เก็บไฟล์ (Storage)
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, 'uploads/'); // เก็บในโฟลเดอร์ uploads
    },
    filename: (req, file, cb) => {
        // ตั้งชื่อไฟล์ใหม่: timestamp + นามสกุลเดิม (กันชื่อซ้ำ)
        const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
        cb(null, uniqueSuffix + path.extname(file.originalname));
    }
});

// ตัวกรองไฟล์ (รับเฉพาะรูปภาพ)
const fileFilter = (req, file, cb) => {
    if (file.mimetype.startsWith('image/')) {
        cb(null, true);
    } else {
        cb(new Error('Not an image! Please upload only images.'), false);
    }
};

const upload = multer({ 
    storage: storage,
    limits: { fileSize: 5 * 1024 * 1024 } // จำกัด 5MB
});

// Export Middleware และ Controller
exports.uploadMiddleware = upload.single('image'); // รับ field ชื่อ 'image'

exports.uploadImage = (req, res) => {
    if (!req.file) {
        return res.status(400).json({ success: false, error: 'No file uploaded' });
    }
    // ส่ง URL รูปกลับไป
    const imageUrl = `http://localhost:5000/uploads/${req.file.filename}`;
    res.json({ success: true, url: imageUrl });
};
""",

    # 2. สร้าง Route Upload
    "src/routes/uploadRoutes.js": """
const express = require('express');
const router = express.Router();
const { uploadMiddleware, uploadImage } = require('../controllers/uploadController');

router.post('/', uploadMiddleware, uploadImage);

module.exports = router;
""",

    # 3. อัปเดต server.js ให้เปิดโฟลเดอร์ uploads เป็น Public
    "server.js": """
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const http = require('http');
const path = require('path'); // เพิ่ม path
const { Server } = require('socket.io');
const connectDB = require('./src/config/db');

connectDB();

const app = express();
const server = http.createServer(app);

const io = new Server(server, {
    cors: { origin: "*", methods: ["GET", "POST"] } // อนุญาตทั้งหมดเพื่อความง่าย
});
app.set('io', io);

app.use(cors());
app.use(express.json());

// 🔥 เปิดให้เข้าถึงไฟล์รูปภาพได้ (Static Serve)
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// Routes
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes'));
app.use('/api/upload', require('./src/routes/uploadRoutes')); // <--- เพิ่ม Route Upload

// Socket Logic
io.on('connection', (socket) => {
    console.log('⚡ Client connected:', socket.id);
    socket.on('join_shop', (slug) => socket.join(slug));
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
    console.log(`🔥 Server running on port ${PORT}`);
    console.log(`   --> Uploads: http://localhost:${PORT}/uploads/`);
});
""",

    # ==============================
    # 📸 FRONTEND: IMAGE REQUEST
    # ==============================

    # 4. สร้างหน้าขอรูปภาพ (Request Image Page)
    "src/app/r/[slug]/image/page.tsx": """
'use client';
import { useParams, useRouter } from 'next/navigation';
import { useState } from 'react';

export default function ImageRequestPage() {
  const params = useParams();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [caption, setCaption] = useState('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return alert("กรุณาเลือกรูปภาพ");
    
    setLoading(true);

    try {
        // 1. Upload Image ก่อน
        const formData = new FormData();
        formData.append('image', file);
        
        const uploadRes = await fetch('http://localhost:5000/api/upload', {
            method: 'POST',
            body: formData
        });
        const uploadData = await uploadRes.json();
        
        if (!uploadData.success) throw new Error("Upload Failed");

        // 2. ส่ง Request เข้าคิว (พร้อม URL รูป)
        const res = await fetch('http://localhost:5000/api/requests', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                shop_slug: params.slug,
                type: 'image',
                price: 50,
                content: {
                    image_url: uploadData.url,
                    note: caption
                }
            })
        });

        if (res.ok) {
            alert("✅ ส่งรูปขึ้นจอแล้ว! รออนุมัติ");
            router.push(`/r/${params.slug}`);
        }
    } catch (err) {
        console.error(err);
        alert("เกิดข้อผิดพลาดในการส่งข้อมูล");
    } finally {
        setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 font-sans flex flex-col items-center">
      <div className="w-full max-w-md">
        <h1 className="text-2xl font-bold mb-6 text-center">📸 ส่งรูปขึ้นจอ</h1>
        
        <form onSubmit={handleSubmit} className="space-y-4">
            
            {/* File Input */}
            <div className="bg-slate-800 border-2 border-dashed border-slate-600 rounded-xl p-8 text-center cursor-pointer hover:border-purple-500 transition relative">
                <input 
                    type="file" 
                    accept="image/*" 
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                {file ? (
                    <div className="text-green-400 font-bold">✅ เลือกรูป: {file.name}</div>
                ) : (
                    <div className="text-slate-400">
                        <span className="text-2xl block mb-2">📂</span>
                        จิ้มตรงนี้เพื่อเลือกรูป
                    </div>
                )}
            </div>

            <div>
                <label className="block text-sm text-gray-400 mb-1">แคปชั่น (Optional)</label>
                <input 
                    type="text" 
                    value={caption}
                    onChange={(e) => setCaption(e.target.value)}
                    placeholder="HBD เพื่อนสาว!" 
                    className="w-full bg-slate-800 border border-slate-700 p-4 rounded-xl focus:outline-none focus:border-purple-500 transition" 
                />
            </div>

            <button disabled={loading} type="submit" className="w-full mt-4 bg-gradient-to-r from-pink-600 to-purple-600 p-4 rounded-xl font-bold text-lg hover:opacity-90 transition disabled:opacity-50">
                {loading ? 'กำลังอัปโหลด...' : '💸 จ่าย 50 บาท & ส่งรูป'}
            </button>
            
            <button type="button" onClick={() => router.back()} className="w-full p-4 text-slate-400 hover:text-white">
                ยกเลิก
            </button>
        </form>
      </div>
    </div>
  );
}
""",

    # 5. อัปเดต Display ให้โชว์รูปจริงๆ (<img> tag)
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
    const socket = io(SOCKET_URL);
    if (params.slug) socket.emit('join_shop', params.slug);

    socket.on('play_now', (data) => {
        console.log("New Content:", data);
        setCurrent(data);
        
        // Auto Clear after 30 seconds (Optional)
        // setTimeout(() => setCurrent(null), 30000);
    });

    return () => { socket.disconnect(); };
  }, [params.slug]);

  return (
    <div className="min-h-screen bg-green-500 overflow-hidden relative font-sans flex items-center justify-center">
      
      {/* Status Badge */}
      <div className="absolute top-4 right-4 bg-black/50 text-white px-4 py-2 rounded-full text-sm z-50">
        🔴 Live: {params.slug}
      </div>

      {!current ? (
          <div className="text-white/50 font-bold text-2xl animate-pulse">
             Waiting for content...
          </div>
      ) : (
          /* --- DYNAMIC CONTENT --- */
          <div className="w-full h-full flex items-center justify-center p-10">
            
            {current.type === 'song' && (
                <div className="bg-black/90 text-white p-12 rounded-[3rem] border-l-[16px] border-purple-500 shadow-2xl w-full max-w-4xl flex items-center gap-10 animate-slide-up">
                    <div className="w-32 h-32 bg-purple-600 rounded-full flex items-center justify-center text-6xl animate-spin-slow shadow-lg shadow-purple-500/50">
                        🎵
                    </div>
                    <div>
                        <p className="text-gray-400 text-lg uppercase tracking-wider mb-2">Now Playing</p>
                        <h1 className="text-6xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400 mb-4 leading-tight">
                            {current.content.title}
                        </h1>
                        <p className="text-3xl text-white font-medium">{current.content.artist}</p>
                        {current.content.note && <div className="mt-4 bg-white/10 p-4 rounded-xl text-xl">💬 "{current.content.note}"</div>}
                    </div>
                </div>
            )}

            {current.type === 'image' && (
                <div className="relative animate-pop-in max-w-5xl">
                    <div className="absolute -inset-4 bg-gradient-to-r from-pink-600 to-purple-600 rounded-[3rem] blur-lg opacity-75"></div>
                    <div className="relative bg-black p-4 rounded-[2.5rem] shadow-2xl overflow-hidden">
                        <img 
                            src={current.content.image_url} 
                            alt="User Upload" 
                            className="max-h-[80vh] object-contain rounded-2xl"
                        />
                        {current.content.note && (
                            <div className="absolute bottom-10 left-0 right-0 text-center">
                                <span className="bg-black/70 text-white text-3xl font-bold px-8 py-4 rounded-full backdrop-blur-md">
                                    {current.content.note}
                                </span>
                            </div>
                        )}
                    </div>
                </div>
            )}

          </div>
      )}
    </div>
  );
}
"""
}

def setup_upload():
    print("📸 Setting up Image Upload System...")
    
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

    print("\n✅ Upload System Ready!")
    print("⚠️  Action Required: Install 'multer' in backend.")

if __name__ == "__main__":
    setup_upload()