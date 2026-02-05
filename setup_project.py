import os

# โครงสร้างโปรเจกต์และเนื้อหาไฟล์
project_structure = {
    "src/config": {
        "db.js": """
const mongoose = require('mongoose');

const connectDB = async () => {
    try {
        const conn = await mongoose.connect(process.env.MONGO_URI);
        console.log(`✅ MongoDB Connected: ${conn.connection.host}`);
    } catch (error) {
        console.error(`❌ Error: ${error.message}`);
        process.exit(1);
    }
};

module.exports = connectDB;
"""
    },
    "src/models": {
        "Shop.js": """
const mongoose = require('mongoose');

const shopSchema = new mongoose.Schema({
    slug: { type: String, required: true, unique: true },
    name: { type: String, required: true },
    status: { type: String, default: 'active' },
    pricing: {
        song: Number,
        message: Number,
        image: Number
    },
    display_config: Object
}, { collection: 'shops', timestamps: true });

module.exports = mongoose.model('Shop', shopSchema);
"""
    },
    "src/controllers": {
        "shopController.js": """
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
"""
    },
    "src/routes": {
        "shopRoutes.js": """
const express = require('express');
const router = express.Router();
const { getShopBySlug } = require('../controllers/shopController');

router.get('/:slug', getShopBySlug);

module.exports = router;
"""
    },
    ".": {
        ".env": """
PORT=5000
MONGO_URI=mongodb://localhost:27017/upzone_db
NODE_ENV=development
""",
        "server.js": """
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const connectDB = require('./src/config/db');

// Connect to Database
connectDB();

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// Routes
app.use('/api/shop', require('./src/routes/shopRoutes'));

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
    console.log(`🔥 Server running on port ${PORT}`);
    console.log(`🔗 Test API: http://localhost:${PORT}/api/shop/space-bar`);
});
""",
        "package.json": """
{
  "name": "upzone-backend",
  "version": "1.0.0",
  "description": "UPZone API",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "mongoose": "^7.6.3"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
"""
    }
}

def create_structure():
    print("🚀 Starting UPZone Project Setup...")
    
    for folder, files in project_structure.items():
        # สร้าง Folder (ถ้ายังไม่มี)
        if folder != ".":
            os.makedirs(folder, exist_ok=True)
            print(f"📁 Created: {folder}")
        
        # สร้างไฟล์และเขียนโค้ด
        for filename, content in files.items():
            path = os.path.join(folder, filename)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content.strip())
            print(f"   📄 Created: {filename}")

    print("\n✅ Setup Complete! Ready to install dependencies.")

if __name__ == "__main__":
    create_structure()