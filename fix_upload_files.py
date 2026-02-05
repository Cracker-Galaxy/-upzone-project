import os

# หาตำแหน่งโฟลเดอร์ปัจจุบัน (Backend Root)
BACKEND_DIR = os.getcwd()

files_to_create = {
    # 1. สร้าง Controller สำหรับ Upload (ถ้าไม่มี อันนี้พังแน่)
    "src/controllers/uploadController.js": """
const multer = require('multer');
const path = require('path');

// ตั้งค่าที่เก็บไฟล์ (Storage)
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, 'uploads/'); // เก็บในโฟลเดอร์ uploads
    },
    filename: (req, file, cb) => {
        // ตั้งชื่อไฟล์ใหม่: timestamp + นามสกุลเดิม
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

// Export Middleware
exports.uploadMiddleware = upload.single('image'); 

// Export Controller Function
exports.uploadImage = (req, res) => {
    if (!req.file) {
        return res.status(400).json({ success: false, error: 'No file uploaded' });
    }
    // ส่ง URL รูปกลับไป
    const imageUrl = `http://localhost:5000/uploads/${req.file.filename}`;
    res.json({ success: true, url: imageUrl });
};
""",

    # 2. สร้าง Route Upload (ตัวการที่ Error ฟ้องว่าหาไม่เจอ)
    "src/routes/uploadRoutes.js": """
const express = require('express');
const router = express.Router();
// Import Controller ที่เพิ่งสร้างด้านบน
const { uploadMiddleware, uploadImage } = require('../controllers/uploadController');

// กำหนด Route POST /api/upload
router.post('/', uploadMiddleware, uploadImage);

module.exports = router;
"""
}

def fix_files():
    print("🔧 Fixing missing upload files...")
    
    # เช็คและสร้างโฟลเดอร์ uploads ถ้ายังไม่มี
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
        print("   📂 Created 'uploads' folder")

    for filename, content in files_to_create.items():
        path = os.path.join(BACKEND_DIR, filename)
        
        # ตรวจสอบว่าโฟลเดอร์ปลายทางมีไหม ถ้าไม่มีให้สร้าง
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"   ✅ Created: {filename}")

    print("\n🎉 Fix Complete! Please restart your server.")

if __name__ == "__main__":
    fix_files()