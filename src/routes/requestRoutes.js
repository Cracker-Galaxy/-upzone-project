const express = require('express');
const router = express.Router();
const { createRequest, getRequestsByShop, updateStatus } = require('../controllers/requestController');

router.post('/', createRequest);
router.get('/:slug', getRequestsByShop);
router.put('/:id/status', updateStatus); // <--- เพิ่ม Route นี้

module.exports = router;