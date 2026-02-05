const Request = require('../models/Request');

// แจ้งชำระเงิน (อัปโหลดสลิป)
exports.submitSlip = async (req, res) => {
    try {
        const { requestId } = req.body;
        
        // ตรวจสอบว่ามีไฟล์สลิปไหม (ใช้ Middleware upload ตัวเดิม)
        if (!req.file) return res.status(400).json({ success: false, message: 'Slip is required' });

        const slipUrl = `http://localhost:5000/uploads/${req.file.filename}`;

        // 🔥 SIMULATION: จำลองการตรวจสลิป (ดีเลย์ 2 วินาที)
        // ในระบบจริงตรงนี้จะยิงไป SlipOK / EasySlip API
        setTimeout(async () => {
            const updatedRequest = await Request.findByIdAndUpdate(requestId, {
                status: 'pending', // เปลี่ยนสถานะเป็น รอร้านอนุมัติ
                slip_url: slipUrl
            }, { new: true });

            // Trigger Socket บอกร้านว่า "มีเงินเข้า!"
            if(updatedRequest) {
                req.app.get('io').to(updatedRequest.shop_slug).emit('new_request', updatedRequest);
            }
        }, 2000);

        res.json({ success: true, message: 'Verifying slip...', slip_url: slipUrl });

    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};