require('dotenv').config();
const express = require('express');
const cors = require('cors');
const http = require('http');
const path = require('path');
const { Server } = require('socket.io');
const connectDB = require('./src/config/db');

connectDB();

const app = express();
const server = http.createServer(app);

const io = new Server(server, {
    cors: { origin: "*", methods: ["GET", "POST", "PUT"] }
});
app.set('io', io);

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use('/uploads', express.static(path.join(__dirname, 'uploads')));

// --- Routes ---
app.use('/api/shop', require('./src/routes/shopRoutes'));
app.use('/api/requests', require('./src/routes/requestRoutes'));
app.use('/api/upload', require('./src/routes/uploadRoutes'));
app.use('/api/payment', require('./src/routes/paymentRoutes'));
app.use('/api/admin', require('./src/routes/adminRoutes')); // <--- เพิ่ม Route Admin

// Socket Connection
io.on('connection', (socket) => {
    console.log('⚡ Client connected:', socket.id);
    socket.on('join_shop', (slug) => {
        socket.join(slug);
        console.log(`🔌 Socket ${socket.id} joined room: ${slug}`);
    });
});

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => {
    console.log(`🔥 UPZone Server running on port ${PORT}`);
    console.log(`   👑 Admin API Ready`);
});