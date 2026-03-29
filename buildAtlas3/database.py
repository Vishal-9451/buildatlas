import pymongo
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import pandas as pd
from bson import ObjectId

import pymongo
import os
from dotenv import load_dotenv
import pymongo
import os
from dotenv import load_dotenv

load_dotenv()

# 1. Check karein ki URI load ho raha hai ya nahi
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("❌ Error: .env file mein 'MONGO_URI' nahi mila!")

try:
    # 2. Connection initialize karein
    client = pymongo.MongoClient(
        MONGO_URI, 
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=5000
    )
    
    # 3. Database select karein (Apna sahi DB name yahan likhein)
    db = client['BuildAtlasDB'] 
    
    # 4. Connection test karein
    client.admin.command('ping')
    print("✅ MongoDB Atlas connected!")

except Exception as e:
    print(f"❌ Connection Fail: {e}")
    # Agar connection fail ho, toh empty dictionary ya error handle karein
    raise SystemExit("Application band ho rahi hai kyunki Database connect nahi hua.")

# --- AB YE LINES SAHI KAAM KARENGI ---
projects = db["projects"]        # 🏢 Project overview
inventory = db["inventory"]      # 📦 Materials/Stock
labour = db["labour"]            # 👷 Workers/Attendance
disasters = db["disasters"]     # 🌍 Earthquake alerts

class BuildAtlasDB:
    @staticmethod
    def init_project(user_id="default"):
        """🏢 Initialize new construction project"""
        project = {
            "user_id": user_id,
            "name": "My Project",
            "total_cost": 0,
            "predicted_cost": 48500000,
            "progress": 0,
            "days_left": 180,
            "workers": 150,
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        projects.update_one({"user_id": user_id}, {"$set": project}, upsert=True)
        return project

    @staticmethod
    def get_project(user_id):
        """📊 Get project dashboard data"""
        proj = projects.find_one({"user_id": user_id})
        if not proj:
            return BuildAtlasDB.init_project(user_id)
        return proj

    @staticmethod
    def add_bill(user_id, bill_data, ocr_text):
        """🧾 Save scanned bill"""
        bill = {
            "user_id": user_id,
            "supplier": bill_data['supplier'],
            "date": bill_data['date'],
            "total": bill_data['total'],
            "materials": bill_data['materials'],
            "ocr_text": ocr_text[:2000],  # Limit text size
            "created_at": datetime.now()
        }
        bill_id = bills.insert_one(bill).inserted_id
        
        # Update project total cost
        projects.update_one(
            {"user_id": user_id},
            {"$inc": {"total_cost": bill_data['total']}, 
             "$set": {"updated_at": datetime.now()}}
        )
        return str(bill_id)

    @staticmethod
    def get_bills(user_id, limit=10):
        """💰 Get recent bills"""
        return list(bills.find({"user_id": user_id})
                   .sort("created_at", -1).limit(limit))

    @staticmethod
    def save_attendance(user_id, df):
        """👷 Save daily worker attendance"""
        record = {
            "user_id": user_id,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_workers": len(df),
            "present": len(df[df['Status']=='Present']),
            "half_day": len(df[df['Status']=='Half Day']),
            "absent": len(df[df['Status']=='Absent']),
            "productivity": (len(df[df['Status']=='Present']) / len(df)) * 100,
            "workers": df.to_dict('records'),
            "created_at": datetime.now()
        }
        workers.insert_one(record)

    @staticmethod
    def get_attendance_history(user_id, days=30):
        """📈 Worker attendance history"""
        return list(workers.find({
            "user_id": user_id,
            "created_at": {"$gte": datetime.now() - timedelta(days=days)}
        }).sort("created_at", -1))

    @staticmethod
    def save_weather(city, data):
        """🌦️ Save weather data"""
        weather_data.insert_one({
            "city": city,
            "data": data,
            "timestamp": datetime.now()
        })

    @staticmethod
    def save_chat(user_id, user_msg, ai_response):
        """🤖 Save chat history"""
        chat_history.insert_one({
            "user_id": user_id,
            "user_message": user_msg,
            "ai_response": ai_response,
            "timestamp": datetime.now()
        })

db = BuildAtlasDB()