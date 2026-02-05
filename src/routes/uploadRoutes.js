const express = require('express');
const router = express.Router();
// Import Controller ที่เพิ่งสร้างด้านบน
const { uploadMiddleware, uploadImage } = require('../controllers/uploadController');

// กำหนด Route POST /api/upload
router.post('/', uploadMiddleware, uploadImage);

module.exports = router;