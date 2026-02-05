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