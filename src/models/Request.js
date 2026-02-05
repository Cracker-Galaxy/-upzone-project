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