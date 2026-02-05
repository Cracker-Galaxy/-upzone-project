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