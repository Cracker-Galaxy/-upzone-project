const express = require('express');
const router = express.Router();
const { submitSlip } = require('../controllers/paymentController');
const { uploadMiddleware } = require('../controllers/uploadController'); // ใช้ตัว upload เดิม

router.post('/slip', uploadMiddleware, submitSlip);

module.exports = router;