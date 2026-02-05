const Shop = require('../models/Shop');

// @desc    Get shop by slug
// @route   GET /api/shop/:slug
// @access  Public
exports.getShopBySlug = async (req, res) => {
    try {
        const shop = await Shop.findOne({ slug: req.params.slug });
        
        if (!shop) {
            return res.status(404).json({ success: false, message: 'Shop not found' });
        }

        res.json({ success: true, data: shop });
    } catch (error) {
        res.status(500).json({ success: false, error: error.message });
    }
};