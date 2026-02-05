const express = require('express');
const router = express.Router();
const { getSystemStats, getAllShops, createShop } = require('../controllers/adminController');

router.get('/stats', getSystemStats);
router.get('/shops', getAllShops);
router.post('/shops', createShop);

module.exports = router;