const Shop = require('../models/Shop');
const Request = require('../models/Request');

// ดูภาพรวมระบบ (รายได้รวม / จำนวนร้าน)
exports.getSystemStats = async (req, res) => {
    try {
        const shopCount = await Shop.countDocuments();
        const requestCount = await Request.countDocuments();
        
        // คำนวณรายได้รวม (Mockup: เอาทุก transaction มาบวกกัน)
        // ของจริงต้องแยก platform_fee ออกมา
        const requests = await Request.find({ status: { $in: ['played', 'approved'] } });
        const totalRevenue = requests.reduce((acc, curr) => acc + (curr.price || 0), 0);

        res.json({
            success: true,
            data: {
                shops: shopCount,
                requests: requestCount,
                revenue: totalRevenue
            }
        });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// ดึงรายชื่อร้านทั้งหมด
exports.getAllShops = async (req, res) => {
    try {
        const shops = await Shop.find().sort({ createdAt: -1 });
        res.json({ success: true, data: shops });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};

// สร้างร้านใหม่ (Feature สำคัญของ SaaS)
exports.createShop = async (req, res) => {
    try {
        const { name, slug, pricing } = req.body;
        
        // เช็คว่า Slug ซ้ำไหม
        const existingShop = await Shop.findOne({ slug });
        if (existingShop) {
            return res.status(400).json({ success: false, message: 'URL ร้านนี้ถูกใช้ไปแล้ว' });
        }

        const newShop = await Shop.create({
            name,
            slug,
            pricing: pricing || { song: 20, message: 0, image: 50 },
            status: 'active'
        });

        res.status(201).json({ success: true, data: newShop });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};