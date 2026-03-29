import os
from dotenv import load_dotenv
import pymongo

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

print("🔍 Testing MongoDB Connection...")
print("URI (hidden):", MONGO_URI[:50] + "..." if MONGO_URI else "❌ .env missing!")

try:
    client = pymongo.MongoClient(MONGO_URI)
    client.admin.command('ping')
    print("✅ MongoDB Connected!")
    print("📁 Database:", client.list_database_names())
    print("🎉 READY TO RUN APP!")
except Exception as e:
    print("❌ ERROR:", e)
    print("💡 Check .env file!")
    