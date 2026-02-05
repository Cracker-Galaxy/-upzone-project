import pymongo
from datetime import datetime, timedelta
import hashlib

# --- CONFIGURATION ---
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "upzone_db"

def get_database():
    client = pymongo.MongoClient(MONGO_URI)
    return client[DB_NAME]

def generate_hash(text):
    """จำลองการ Hash Password หรือ Slip"""
    return hashlib.sha256(text.encode()).hexdigest()

def init_db():
    db = get_database()
    
    # ⚠️ WARNING: ลบ DB เก่าทิ้งทั้งหมด (ใช้เฉพาะตอน Dev เริ่มต้น)
    print(f"🗑️  Dropping database: {DB_NAME}...")
    db.client.drop_database(DB_NAME)
    
    print(f"🔨 Creating new structure for UPZone...")

    # ==========================================
    # 1. SETUP USERS (Admin & Shop Owners)
    # ==========================================
    users_col = db["users"]
    
    # Super Admin
    admin_id = users_col.insert_one({
        "username": "admin",
        "password_hash": generate_hash("admin123"),
        "role": "super_admin",
        "name": "UPZone System Admin",
        "created_at": datetime.now()
    }).inserted_id

    # Shop Owner (เจ้าของร้านตัวอย่าง)
    shop_owner_id = users_col.insert_one({
        "username": "bar_owner",
        "password_hash": generate_hash("123456"),
        "role": "shop_owner",
        "name": "Bar Owner 01",
        "created_at": datetime.now()
    }).inserted_id

    print("✅ Users created.")

    # ==========================================
    # 2. SETUP SHOPS (Multi-Tenant Core)
    # ==========================================
    shops_col = db["shops"]
    
    shop_data = {
        "owner_id": shop_owner_id,
        "name": "Space Bar & Bistro",
        "slug": "space-bar",  # ใช้สำหรับ URL: upzone.com/r/space-bar
        "status": "active",
        "bank_account": {
            "bank_name": "KBANK",
            "account_no": "123-4-56789-0",
            "account_name": "Mr. Bar Owner"
        },
        "pricing": {
            "song": 20,
            "message": 10,
            "image": 50
        },
        "display_config": {
            "theme": "cyberpunk",
            "marquee_speed": 5
        },
        "created_at": datetime.now()
    }
    shop_id = shops_col.insert_one(shop_data).inserted_id
    
    # Index: Slug ต้องไม่ซ้ำ (Unique)
    shops_col.create_index("slug", unique=True)
    print("✅ Shop created (Space Bar).")

    # ==========================================
    # 3. SETUP PUBLIC USERS (ลูกค้าที่สแกน QR)
    # ==========================================
    public_users_col = db["public_users"]
    
    public_user_id = public_users_col.insert_one({
        "line_uid": "U1234567890abcdef...", # สมมติว่า Login ผ่าน Line
        "display_name": "Nong Som",
        "avatar_url": "https://example.com/avatar.jpg",
        "last_active_shop": shop_id,
        "created_at": datetime.now()
    }).inserted_id
    
    print("✅ Public User created.")

    # ==========================================
    # 4. SETUP TRANSACTIONS (การเงิน)
    # ==========================================
    transactions_col = db["transactions"]
    
    trans_data = {
        "shop_id": shop_id,
        "user_id": public_user_id,
        "amount": 50.00,
        "net_platform_income": 5.00,  # 10%
        "net_shop_income": 45.00,
        "slip_image": "https://s3.aws.../slip1.jpg",
        "slip_hash": generate_hash("unique_slip_data_content"), # ป้องกันสลิปซ้ำ
        "status": "verified", # verified, pending, rejected
        "type": "image_request",
        "created_at": datetime.now()
    }
    trans_id = transactions_col.insert_one(trans_data).inserted_id
    
    # Index: ป้องกันสลิปซ้ำในร้านเดียวกัน
    transactions_col.create_index([("shop_id", 1), ("slip_hash", 1)], unique=True)
    print("✅ Transaction created.")

    # ==========================================
    # 5. SETUP REQUESTS (คิวขึ้นจอ)
    # ==========================================
    requests_col = db["requests"]
    
    request_data = {
        "shop_id": shop_id,
        "user_id": public_user_id,
        "transaction_id": trans_id,
        "type": "image", # song, message, image
        "content": {
            "url": "https://example.com/funny-photo.jpg",
            "caption": "HBD นะจ๊ะเพื่อนสาว"
        },
        "status": "pending", # pending -> approved -> on_screen -> finished
        "queue_order": 1,
        "created_at": datetime.now()
    }
    requests_col.insert_one(request_data)
    
    # Index: การดึงข้อมูลขึ้นจอต้องเร็ว (ตามร้าน และ สถานะ)
    requests_col.create_index([("shop_id", 1), ("status", 1)])
    print("✅ Request Queue created.")

    # ==========================================
    # 6. SETUP LOGS & SYSTEM
    # ==========================================
    db["system_logs"].insert_one({
        "level": "INFO",
        "message": "System initialized successfully",
        "timestamp": datetime.now()
    })
    
    print("\n🎉 UPZone Database Initialized Successfully!")
    print(f"📌 MongoDB: {MONGO_URI}{DB_NAME}")
    print(f"🔑 Demo Shop Slug: space-bar")

if __name__ == "__main__":
    init_db()