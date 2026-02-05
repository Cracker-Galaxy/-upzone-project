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