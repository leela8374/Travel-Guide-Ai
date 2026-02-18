import os
import pymongo
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "travel_guide_ai"

client = None
db = None

def get_database():
    global client, db
    if db is not None:
        return db
    
    try:
        client = pymongo.MongoClient(MONGO_URI)
        db = client[DB_NAME]
        # Swiftly check connection
        client.admin.command('ping')
        print("Connected to MongoDB successfully.")
        return db
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return None
